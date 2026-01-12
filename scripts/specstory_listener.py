#!/usr/bin/env python3
"""Simple local HTTP listener that accepts JSON POSTs and appends them to
.specstory/YYYY-MM/YYYY-MM-DD.md safely (with backups and UTF-8 BOM).

Usage:
  python scripts/specstory_listener.py --host 127.0.0.1 --port 8765

POST /log with JSON {
  "question": "...",
  "answer": "...",
  "context": "..."
  optional: "date": ISO timestamp
}

This is intended to be used locally (only binds to localhost by default).
"""
import argparse
import json
import os
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse
from datetime import datetime
from pathlib import Path


def timestamp_now():
    return datetime.now().strftime('%Y%m%d%H%M%S')


def ensure_dir(path: Path):
    path.mkdir(parents=True, exist_ok=True)


def encode_with_bom(text: str, with_bom: bool = True) -> bytes:
    b = text.encode('utf-8')
    if not with_bom:
        return b
    return b'\xEF\xBB\xBF' + b


def append_entry(base_dir: Path, question: str, answer: str, context: str = '', when: datetime = None):
    when = when or datetime.now()
    month = when.strftime('%Y-%m')
    day = when.strftime('%Y-%m-%d') + '.md'
    month_dir = base_dir / '.specstory' / month
    ensure_dir(month_dir)
    file_path = month_dir / day

    header = f"### {when.strftime('%Y-%m-%d %H:%M:%S')}\n"
    entry = header
    if question:
        entry += f"**질문:** {question}\n\n"
    if answer:
        entry += f"**응답:** {answer}\n\n"
    if context:
        entry += f"**컨텍스트:** {context}\n\n"
    entry += '---\n\n'

    data = encode_with_bom(entry, True)

    # If file exists, create a timestamped backup then append
    if file_path.exists():
        try:
            existing = file_path.read_bytes()
            bak = file_path.with_name(file_path.name + '.bak-' + timestamp_now())
            bak.write_bytes(existing)
        except Exception as e:
            print('Warning: failed to create backup:', e)

        try:
            # preserve existing bytes (assume they are utf-8 already)
            combined = existing + data
            file_path.write_bytes(combined)
        except Exception as e:
            print('Error writing log file:', e)
            raise
    else:
        try:
            file_path.write_bytes(data)
        except Exception as e:
            print('Error creating log file:', e)
            raise


class SpecStoryHandler(BaseHTTPRequestHandler):
    server_version = 'SpecStoryListener/0.1'

    def _send(self, code=200, body=''):
        self.send_response(code)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(body.encode('utf-8'))

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path != '/log':
            self._send(404, json.dumps({'error': 'Not found'}))
            return

        length = int(self.headers.get('Content-Length', '0'))
        if length == 0:
            self._send(400, json.dumps({'error': 'Empty body'}))
            return

        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode('utf-8'))
        except Exception:
            self._send(400, json.dumps({'error': 'Invalid JSON'}))
            return

        question = payload.get('question') or ''
        answer = payload.get('answer') or ''
        context = payload.get('context') or ''
        date_s = payload.get('date')
        when = None
        if date_s:
            try:
                when = datetime.fromisoformat(date_s.replace('Z', '+00:00'))
            except Exception:
                when = None

        try:
            base_dir = Path.cwd()
            append_entry(base_dir, question, answer, context, when)
        except Exception as e:
            self._send(500, json.dumps({'error': str(e)}))
            return

        self._send(200, json.dumps({'ok': True}))


def run_server(host: str, port: int):
    server = HTTPServer((host, port), SpecStoryHandler)
    print(f'Listening on http://{host}:{port}/log  (POST JSON)')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('Shutting down')
        server.server_close()


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--host', default='127.0.0.1')
    p.add_argument('--port', type=int, default=8765)
    args = p.parse_args()
    run_server(args.host, args.port)


if __name__ == '__main__':
    main()
