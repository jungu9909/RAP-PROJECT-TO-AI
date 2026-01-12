#!/usr/bin/env python3
"""Simple SpecStory API POST helper.

Usage:
  python scripts/specstory_post.py --url https://specstory.example/api/history --token TOKEN \
    --question "..." --answer "..." --context "..."
"""
import argparse
import json
import sys
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError

def post(url, token, payload):
    data = json.dumps(payload).encode('utf-8')
    req = Request(url, data=data, headers={
        'Content-Type': 'application/json',
        'Authorization': f'Bearer {token}'
    })
    try:
        with urlopen(req) as resp:
            return resp.read().decode('utf-8'), resp.status
    except HTTPError as e:
        return e.read().decode('utf-8'), e.code
    except URLError as e:
        return str(e), None

def main():
    p = argparse.ArgumentParser()
    p.add_argument('--url', required=True)
    p.add_argument('--token', required=True)
    p.add_argument('--question', required=True)
    p.add_argument('--answer', required=True)
    p.add_argument('--context', default='')
    args = p.parse_args()

    payload = {
        'date': __import__('datetime').datetime.utcnow().isoformat() + 'Z',
        'question': args.question,
        'context': args.context,
        'answer': args.answer,
    }

    body, status = post(args.url, args.token, payload)
    if status and 200 <= status < 300:
        print('Posted successfully:', body)
        sys.exit(0)
    else:
        print('Failed to post:', status, body)
        sys.exit(2)

if __name__ == '__main__':
    main()
