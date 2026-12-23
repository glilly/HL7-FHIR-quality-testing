#!/usr/bin/env python3
from __future__ import annotations
import argparse, collections, json, pathlib, re

DEFAULT_UI = 'https://inferno.healthit.gov/suites'


def hosted_session_url(data: dict) -> str:
    """Hosted Inferno session page: {ui}/{test_suite_id}/{session_id}."""
    session_id = (data.get('session_id') or '').strip()
    existing = (data.get('session_url') or '').strip()
    if existing and session_id and existing.rstrip('/').endswith(session_id):
        return existing
    suite_id = (data.get('test_suite_id') or '').strip()
    if not suite_id and existing:
        m = re.match(r'^https?://[^/]+/suites/([^/]+)/[^/]+/?$', existing)
        if m:
            suite_id = m.group(1)
    if not suite_id:
        suite_id = 'us_quality_core_v050'
    ui = (data.get('ui_base') or DEFAULT_UI).rstrip('/')
    if session_id:
        return f'{ui}/{suite_id}/{session_id}'
    return existing


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument('scorecard')
    p.add_argument('--out')
    args = p.parse_args()
    data = json.loads(pathlib.Path(args.scorecard).read_text())
    results = data.get('results', [])
    counts = collections.Counter(r.get('result', 'unknown') for r in results)
    session_id = data.get('session_id', '')
    session_page = hosted_session_url(data)
    suite_id = (data.get('test_suite_id') or '').strip()
    if not suite_id and session_page:
        m = re.match(r'^https?://[^/]+/suites/([^/]+)/', session_page)
        if m:
            suite_id = m.group(1)
    lines = [f"# Inferno Scorecard Summary\n", "\n"]
    lines.append(f"- Session: `{session_id}`\n")
    lines.append(f"- Run: `{data.get('run_id','')}`\n")
    if suite_id:
        lines.append(f"- Test suite: `{suite_id}`\n")
    lines.append(f"- FHIR base URL: `{data.get('url','')}`\n")
    lines.append(f"- Patient IDs: `{data.get('patient_ids','')}`\n")
    if session_page:
        label = session_id or 'session'
        lines.append(f"- Session URL: [{label}]({session_page})\n")
        lines.append(f"- Session URL (plain): {session_page}\n")
    if data.get('api'):
        lines.append(f"- Inferno API (not the session page): `{data['api']}`\n")
    lines.append("\n## Result Counts\n\n")
    for key in ['pass','fail','error','skip','omit','wait','cancel','unknown']:
        if counts.get(key):
            lines.append(f"- {key}: {counts[key]}\n")
    lines.append("\n## Non-Passing Results\n\n")
    for r in results:
        if r.get('result') == 'pass':
            continue
        title = r.get('title') or r.get('test_id') or r.get('test_group_id') or r.get('id')
        msg = (r.get('result_message') or '').replace('\n', ' ')
        lines.append(f"- `{r.get('result','unknown')}` {title}: {msg}\n")
    out = pathlib.Path(args.out) if args.out else pathlib.Path(args.scorecard).with_suffix('.md')
    out.write_text(''.join(lines))
    print(f'SUMMARY={out}')
    if session_page:
        print(f'SESSION_URL={session_page}')
    return 0

if __name__ == '__main__':
    raise SystemExit(main())