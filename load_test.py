"""Run an isolated concurrent classroom exercise against a local web server."""
from __future__ import annotations

import argparse
import json
import statistics
import tempfile
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import engine.log
from web_server import ClassroomHTTPServer, WebRoom, make_handler


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--students', type=int, default=25)
    args = parser.parse_args()
    if not 1 <= args.students <= 100:
        parser.error('--students must be between 1 and 100')

    with tempfile.TemporaryDirectory(prefix='bashquest-load-') as directory:
        engine.log.RESPONSES_CSV = Path(directory) / 'responses.csv'
        room = WebRoom({'max_students': args.students, 'idle_minutes': 15, 'teacher_password': 'load-test'})
        class QuietHandler(make_handler(room)):
            def log_message(self, format, *args):
                pass

        server = ClassroomHTTPServer(('127.0.0.1', 0), QuietHandler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        url = f'http://127.0.0.1:{server.server_port}'
        measurements = {name: [] for name in ('login', 'open', 'command', 'next')}
        errors = []

        def request(path, payload):
            data = json.dumps(payload).encode()
            req = urllib.request.Request(url + path, data=data, headers={'Content-Type': 'application/json'})
            with urllib.request.urlopen(req, timeout=180) as response:
                return json.load(response)

        def student(number):
            nick = f'load{number:03d}'
            result = {}
            start = time.monotonic()
            token = request('/api/login', {'nick': nick})['token']
            result['login'] = time.monotonic() - start
            for name, action, line in [('open', 'open', ''), ('command', 'line', 'pwd'), ('next', 'line', '/next')]:
                start = time.monotonic()
                response = request('/api/student', {'nick': nick, 'token': token, 'action': action, 'line': line})
                result[name] = time.monotonic() - start
                if name == 'command' and '/home/student' not in response.get('text', ''):
                    raise RuntimeError(f'{nick}: unexpected pwd response')
            return result

        started = time.monotonic()
        try:
            with ThreadPoolExecutor(max_workers=args.students) as pool:
                futures = [pool.submit(student, index) for index in range(args.students)]
                for future in as_completed(futures):
                    try:
                        for name, elapsed in future.result().items():
                            measurements[name].append(elapsed)
                    except Exception as error:
                        errors.append(str(error))
        finally:
            server.shutdown()
            thread.join()
            server.server_close()
            room.close()
        print(f'{args.students - len(errors)}/{args.students} students completed in {time.monotonic() - started:.1f}s (including cleanup)')
        for name, values in measurements.items():
            if values:
                print(f'{name}: median {statistics.median(values):.2f}s, max {max(values):.2f}s')
        for error in errors:
            print('ERROR:', error)
        return bool(errors)


if __name__ == '__main__':
    raise SystemExit(main())
