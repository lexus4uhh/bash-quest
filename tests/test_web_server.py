import json
import threading
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

import pytest

from web_server import WebRoom, make_handler


class FakeSession:
    def __init__(self, nick):
        self.nick = nick
        self.seen = set()
        self.task = None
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
    finally:
        server.shutdown()
        thread.join()
        server.server_close()
        r.close()
