#!/usr/bin/env python3
"""Send one audio file to gemini-transcribe-1 (Gemini API) and print the transcript. Standard library only.
音のファイルを1つ、Gemini API の gemini-transcribe-1 に渡して、起こしを出す（この試しと同じ渡し方）。

Usage / 使い方:
  export GEMINI_API_KEY=...        # your own key
  python3 transcribe.py toshishun.wav --lang ja-JP --json answer.json > transcript.txt
What it sends (same as in this test): the audio file only (no prompt text), uploaded with the Files API, and
generationConfig.audioTranscriptionConfig = {"languageCodes": ["ja-JP"]}. Nothing else is set.
With --word-timestamp, {"wordTimestamp": true} is added (the word times are in the --json answer,
candidates[0].content.parts[].audioTranscription.words). 語ごとの時刻を返させるときは --word-timestamp を付ける。
The uploaded file is deleted from the Files API at the end.
"""
import argparse, json, mimetypes, os, sys, time, urllib.request
from pathlib import Path

BASE = 'https://generativelanguage.googleapis.com'
MODEL = 'gemini-transcribe-1'


def call(method, url, key, body=None, headers=None, raw=False, timeout=120):
    h = {'x-goog-api-key': key, **(headers or {})}
    data = body if (raw or body is None) else json.dumps(body).encode()
    if body is not None and not raw:
        h['Content-Type'] = 'application/json'
    with urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=h), timeout=timeout) as r:
        return r.headers, r.read()


def upload(path, key):
    mime = mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
    size = path.stat().st_size
    hdrs, _ = call('POST', f'{BASE}/upload/v1beta/files', key, {'file': {'display_name': path.name}}, headers={
        'X-Goog-Upload-Protocol': 'resumable', 'X-Goog-Upload-Command': 'start',
        'X-Goog-Upload-Header-Content-Length': str(size), 'X-Goog-Upload-Header-Content-Type': mime})
    url = hdrs.get('X-Goog-Upload-URL') or hdrs.get('x-goog-upload-url')
    _, body = call('POST', url, key, path.read_bytes(), raw=True, timeout=600, headers={
        'Content-Length': str(size), 'X-Goog-Upload-Offset': '0', 'X-Goog-Upload-Command': 'upload, finalize'})
    f = json.loads(body)['file']
    while f.get('state') == 'PROCESSING':
        time.sleep(3)
        f = json.loads(call('GET', f"{BASE}/v1beta/{f['name']}", key)[1])
    if f.get('state') != 'ACTIVE':
        sys.exit(f"file state: {f.get('state')}")
    return f, mime


def main():
    p = argparse.ArgumentParser()
    p.add_argument('audio'); p.add_argument('--lang', default='ja-JP'); p.add_argument('--json')
    p.add_argument('--word-timestamp', action='store_true')
    a = p.parse_args()
    key = os.environ.get('GEMINI_API_KEY') or sys.exit('set GEMINI_API_KEY')
    f, mime = upload(Path(a.audio), key)
    try:
        body = {'contents': [{'parts': [{'fileData': {'mimeType': mime, 'fileUri': f['uri']}}]}],
                'generationConfig': {'audioTranscriptionConfig': {'languageCodes': [a.lang], **({'wordTimestamp': True} if a.word_timestamp else {})}}}
        d = json.loads(call('POST', f'{BASE}/v1beta/models/{MODEL}:generateContent', key, body, timeout=600)[1])
        if a.json:
            Path(a.json).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf-8')
        print(''.join(x.get('text', '') for x in d['candidates'][0]['content']['parts']))
    finally:
        try:
            call('DELETE', f"{BASE}/v1beta/{f['name']}", key)
        except Exception:
            pass


if __name__ == '__main__':
    main()
