import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

import engine.log
from web_server import WebRoom, make_handler


class FakeSession:
    def __init__(self, nick):
        self.nick = nick
        self.seen = set()
        self.task = None
        self.pending_task = None
        self.passed = False
        self.solved = self.attempts = self.hints = 0
        self.closed = False

    def next_task(self):
        self.seen.add('t1')
        self.task = {'id': 't1', 'primary_atom': 'NAV.K'}
        self.passed = False
        return 'task text'

    def task_text(self):
        return 'task text'

    def prompt(self):
        return 'student@bash:~$ '

    def submit(self, line):
        self.passed = line == '/check'
        return 'Верно!' if self.passed else 'ran ' + line

    def close(self):
        self.closed = True


def room():
    return WebRoom({'max_students': 1, 'idle_minutes': 15, 'teacher_password': 'пароль'}, FakeSession)


def test_student_resume_requires_secret_and_checks_are_serialized():
    r = room()
    status, login = r.login('masha')
    assert status == 200
    token = login['token']
    assert r.students['masha']['session'].colour.enabled
    assert r.login('masha')[0] == 403
    assert r.login('masha', token)[0] == 200
    assert r.login('petya')[0] == 409
    assert r.student('masha', 'wrong', 'open')[0] == 403
    assert r.student('masha', token, 'open')[1]['text'] == 'task text'
    assert r.student('masha', token, 'line', '/check')[1]['next']
    assert r.student('masha', token, 'line', '')[1]['text'] == 'task text'
    s = r.students['masha']['session']
    r.close()
    assert s.closed


def test_teacher_unicode_password_and_board():
    r = room()
    assert r.teacher_login('no')[0] == 403
    token = r.teacher_login('пароль')[1]['token']
    assert r.board('wrong')[0] == 403
    r.login('masha')
    assert r.board(token)[1]['rows'][0]['nick'] == 'masha'
    r.close()


def test_teacher_can_end_session_and_delete_historical_data(tmp_path, monkeypatch):
    monkeypatch.setattr(engine.log, 'RESPONSES_CSV', tmp_path / 'responses.csv')
    engine.log.write_row(nickname='masha', task_id='old')
    engine.log.write_row(nickname='petya', task_id='keep')
    r = room()
    student_token = r.login('masha')[1]['token']
    teacher_token = r.teacher_login('пароль')[1]['token']
    session = r.students['masha']['session']
    assert r.manage_student('invalid', 'masha', 'delete')[0] == 403
    assert r.manage_student(teacher_token, 'masha', 'end')[1]['ended']
    assert session.closed
    assert r.student('masha', student_token, 'line', 'pwd')[0] == 403
    assert 'masha' in engine.log.RESPONSES_CSV.read_text()
    result = r.manage_student(teacher_token, 'masha', 'delete')[1]
    assert result == {'ended': False, 'deleted_rows': 1}
    journal = engine.log.RESPONSES_CSV.read_text()
    assert 'masha' not in journal and 'petya' in journal
    r.close()


def test_delete_invalidates_a_request_that_already_found_its_entry(tmp_path, monkeypatch):
    monkeypatch.setattr(engine.log, 'RESPONSES_CSV', tmp_path / 'responses.csv')
    r = room()
    token = r.login('masha')[1]['token']
    teacher = r.teacher_login('пароль')[1]['token']
    entry = r.students['masha']
    # Model a request that looked up an entry before the teacher removed it.
    monkeypatch.setattr(r, 'find', lambda *args: entry)
    assert r.manage_student(teacher, 'masha', 'delete')[0] == 200
    assert r.student('masha', token, 'line', 'pwd')[0] == 403
    assert not engine.log.RESPONSES_CSV.exists()
    r.close()


def test_delete_waits_for_inflight_write(tmp_path, monkeypatch):
    monkeypatch.setattr(engine.log, 'RESPONSES_CSV', tmp_path / 'responses.csv')
    entered, release = threading.Event(), threading.Event()

    class WritingSession(FakeSession):
        def submit(self, line):
            entered.set()
            assert release.wait(5)
            engine.log.write_row(nickname=self.nick, task_id='in-flight')
            return 'ok'

    r = WebRoom({'max_students': 1, 'idle_minutes': 15, 'teacher_password': 'secret'}, WritingSession)
    token = r.login('masha')[1]['token']
    teacher = r.teacher_login('secret')[1]['token']
    worker = threading.Thread(target=lambda: r.student('masha', token, 'line', 'pwd'))
    result = []
    manager = threading.Thread(target=lambda: result.append(r.manage_student(teacher, 'masha', 'delete')))
    worker.start()
    assert entered.wait(5)
    manager.start()
    manager.join(0.1)
    assert manager.is_alive()
    release.set()
    worker.join(5)
    manager.join(5)
    assert result[0][1]['deleted_rows'] == 1
    assert 'masha' not in engine.log.RESPONSES_CSV.read_text()
    r.close()


def test_delete_preserves_malformed_journal_on_error(tmp_path, monkeypatch):
    journal = tmp_path / 'responses.csv'
    journal.write_text('nickname,task_id\nmasha\n', encoding='utf-8')
    monkeypatch.setattr(engine.log, 'RESPONSES_CSV', journal)
    r = room()
    teacher = r.teacher_login('пароль')[1]['token']
    assert r.manage_student(teacher, 'masha', 'delete')[0] == 500
    assert journal.read_text(encoding='utf-8') == 'nickname,task_id\nmasha\n'
    r.close()


def test_failed_preparation_is_logged_and_retried_on_open(caplog):
    class RetrySession(FakeSession):
        def next_task(self):
            if not self.pending_task:
                self.pending_task = {'id': 't1'}
                raise RuntimeError('preparation failed')
            self.pending_task = None
            return super().next_task()

    r = WebRoom({'max_students': 1, 'idle_minutes': 15}, RetrySession)
    token = r.login('masha')[1]['token']
    assert r.student('masha', token, 'open')[0] == 500
    assert 'preparation failed' in caplog.text
    assert r.student('masha', token, 'open')[1]['text'] == 'task text'
    assert not r.students['masha']['next']
    r.close()


def test_http_serves_student_and_teacher_pages_and_api():
    r = room()
    try:
        server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(r))
    except PermissionError:
        pytest.skip('local sockets are unavailable in this environment')
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = 'http://127.0.0.1:' + str(server.server_port)
    try:
        assert 'Bash-Quest' in urllib.request.urlopen(url + '/').read().decode()
        assert 'учителя' in urllib.request.urlopen(url + '/teacher').read().decode().lower()
        assert 'previousWord' in urllib.request.urlopen(url + '/terminal-keys.js').read().decode()
        assert '.terminal-body' in urllib.request.urlopen(url + '/terminal.css').read().decode()
        request = urllib.request.Request(url + '/api/login', data=json.dumps({'nick': 'masha'}).encode(), headers={'Content-Type': 'application/json'})
        with urllib.request.urlopen(request) as response:
            assert json.load(response)['token']
        def post(path, payload):
            request = urllib.request.Request(url + path, data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(request) as response:
                return json.load(response)
        teacher = post('/api/teacher', {'password': 'пароль'})['token']
        assert post('/api/manage-student', {'token': teacher, 'nick': 'masha', 'action': 'end'})['ended']
    finally:
        server.shutdown()
        thread.join()
        server.server_close()
        r.close()
