#!/usr/bin/env python3
"""Run the hosted Inferno SMART App Launch groups against Show or iris2, unattended.

The servers have no login. The authorize page asks for a synthetic patient DFN, so
this script fills that form where Inferno waits for a browser. It changes no
code on the server; each run leaves short-lived codes and tokens.

  ./scripts/inferno-smart-run.py                       # all six groups
  ./scripts/inferno-smart-run.py --only backend,ehr
  ./scripts/inferno-smart-run.py --out-dir /tmp/smart  # save redacted results
  SMART_CLIENT_SECRET=... ./scripts/inferno-smart-run.py --dfn 224 \\
      --smart-base https://iris2.vistaplex.org/smart

The client secret comes from SMART_CLIENT_SECRET. Show's is published, so for
Show it defaults to the one in the 2026-12-02 introspection scorecard. Saved results are redacted.
Exit 1 on any fail, error, skip, or unfinished group.
"""
from __future__ import annotations
import argparse, base64, collections, concurrent.futures, html, json, os, pathlib, re, sys, time
import urllib.error, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
CARD = ROOT / '2026/scorecards/inferno/2026-12-02-showfhir-smart-introspection.json'
SHOW = 'https://showfhir.vistaplex.org/smart'
INFERNO = 'https://inferno.healthit.gov/suites'
API = INFERNO + '/api'
LAUNCH = 'openid fhirUser offline_access patient/*.rs'
# name: (suite, group, auth input, scopes)
GROUPS = {
    'backend': ('smart_stu2_2', 'smart_backend_services', 'backend_services_smart_auth_info', 'system/*.rs'),
    'standalone': ('smart_stu2_2', 'smart_full_standalone_launch', 'standalone_smart_auth_info', 'launch/patient ' + LAUNCH),
    'ehr': ('smart_stu2_2', 'smart_full_ehr_launch', 'ehr_smart_auth_info', 'launch ' + LAUNCH),
    'introspection': ('smart_stu2_2', 'smart_token_introspection_stu2_2', 'standalone_smart_auth_info', 'launch/patient ' + LAUNCH),
    'stu1-ehr': ('smart', 'smart_full_ehr_launch', 'ehr_smart_auth_info', 'launch ' + LAUNCH),
    'stu1-standalone': ('smart', 'smart_full_standalone_launch', 'standalone_smart_auth_info',
                        'launch/patient openid fhirUser offline_access patient/*.read'),
}


def api(method: str, path: str, body: dict | None = None):
    req = urllib.request.Request(API + path, method=method, headers={'Content-Type': 'application/json'},
                                 data=None if body is None else json.dumps(body).encode())
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read() or b'null')
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f'{method} {path}: HTTP {exc.code}') from exc


def client_secret(base: str = SHOW) -> str:
    if os.environ.get('SMART_CLIENT_SECRET'):
        return os.environ['SMART_CLIENT_SECRET']
    if base != SHOW:
        raise SystemExit(f'Set SMART_CLIENT_SECRET for {base}')
    for row in json.loads(CARD.read_text())['results']:
        items = row.get('inputs') or []
        for item in json.loads(items) if isinstance(items, str) else items:
            if item['name'] == 'custom_authorization_header' and item.get('value'):
                pair = base64.b64decode(item['value'].split('Basic ', 1)[1]).decode()
                return pair.split(':', 1)[1]
    raise SystemExit('No client secret: set SMART_CLIENT_SECRET')


def browse(url: str, data: dict | None = None) -> str:
    body = None if data is None else urllib.parse.urlencode(data).encode()
    with urllib.request.urlopen(urllib.request.Request(url, data=body), timeout=60) as resp:
        return resp.read().decode('utf-8', 'replace')


def approve(base: str, url: str, dfn: str) -> None:
    """Open the authorize URL; fill the patient form if there is one."""
    page = browse(url)
    if f'action="{base}/authorize"' in page:
        fields = {html.unescape(k): html.unescape(v) for k, v in
                  re.findall(r'type="?hidden"? name="([^"]*)" value="([^"]*)"', page)}
        if 'client_id' not in fields:
            raise RuntimeError('authorize form fields were not found')
        browse(base + '/authorize', {**fields, 'dfn': dfn})


def redact(node, key=''):
    if isinstance(node, dict):
        return {k: 'REDACTED' if k in ('client_secret', 'access_token', 'refresh_token', 'id_token', 'token', 'code')
                and isinstance(v, str) else redact(v, k) for k, v in node.items()
                if k not in ('requests',)}
    if isinstance(node, list):
        out = []
        for item in node:
            if isinstance(item, dict) and re.search(r'token|_code$|authorization_header|authentication_response|introspection_response',
                                                    str(item.get('name') or '')) and 'url' not in item['name'] and 'payload' not in item['name']:
                item = {**item, 'value': 'REDACTED'}
            out.append(redact(item))
        return out
    if isinstance(node, str) and node[:1] in '{[':
        try:
            return json.dumps(redact(json.loads(node)))
        except ValueError:
            return node
    return node


def run(name: str, args, secret: str) -> dict:
    suite, group, auth_name, scopes = GROUPS[name]
    base = args.smart_base
    auth = {'auth_type': 'symmetric', 'use_discovery': 'true', 'auth_url': base + '/authorize',
            'token_url': base + '/token', 'requested_scopes': scopes, 'client_id': 'inferno-show',
            'client_secret': secret, 'pkce_support': 'enabled', 'pkce_code_challenge_method': 'S256',
            'auth_request_method': 'GET'}
    if name == 'backend':
        auth = {'auth_type': 'backend_services', 'use_discovery': 'true', 'token_url': base + '/token',
                'requested_scopes': scopes, 'client_id': 'inferno-backend', 'encryption_algorithm': 'RS384'}
    inputs = [{'name': 'url', 'value': base + '/fhir'}, {'name': auth_name, 'value': json.dumps(auth)}]
    if name == 'introspection':
        pair = base64.b64encode(f'inferno-show:{secret}'.encode()).decode()
        inputs.append({'name': 'custom_authorization_header', 'value': f'Authorization: Basic {pair}'})
    session = api('POST', '/test_sessions', {'test_suite_id': suite})['id']
    link = f'{INFERNO}/{suite}/{session}'
    group_id = f'{suite}-{group}'
    state = ''
    deadline = time.time() + args.timeout_seconds
    run_id = api('POST', '/test_runs', {'test_session_id': session, 'test_group_id': group_id, 'inputs': inputs})['id']
    done_waits = set()
    while time.time() < deadline:
        state = api('GET', f'/test_runs/{run_id}')['status']
        if state in ('done', 'cancelled', 'errored', 'error'):
            break
        if state == 'waiting':
            rows = api('GET', f'/test_runs/{run_id}/results')
            waits = [r for r in rows if r['result'] == 'wait' and r.get('test_id') and r['id'] not in done_waits]
            for row in waits:
                text = html.unescape(row.get('result_message') or '')
                hit = re.search(re.escape(base) + r'/authorize\?[^\s)\]"\'<>]+', text)
                if hit:
                    approve(base, hit.group(0), args.dfn)
                elif row['test_id'].endswith('smart_app_launch'):
                    to = f'{INFERNO}/custom/{suite}/launch'
                    browse(f'{base}/ehr-launch?' + urllib.parse.urlencode({'dfn': args.dfn, 'to': to}))
                else:
                    raise RuntimeError(f"unknown wait at {row['test_id']}: {link}")
                done_waits.add(row['id'])
        time.sleep(2)
    results = api('GET', f'/test_runs/{run_id}/results')
    latest = {}
    for row in sorted(results, key=lambda r: r['created_at']):
        if row.get('test_id'):
            latest[row['test_id']] = row
    counts = collections.Counter(r['result'] for r in latest.values())
    bad = [(r['test_id'].split('-', 1)[1], r['result'], (r.get('result_message') or '')[:300], r.get('optional'))
           for r in latest.values() if r['result'] not in ('pass', 'omit')]
    ok = state == 'done' and not bad and counts['pass'] > 0
    if args.out_dir:
        path = pathlib.Path(args.out_dir)
        host = urllib.parse.urlparse(base).hostname.split('.')[0]
        path.mkdir(parents=True, exist_ok=True)
        (path / f'{time.strftime("%Y-%m-%d", time.gmtime())}-{host}-smart-{name}.json').write_text(json.dumps(
            {'session_id': session, 'session_url': link, 'suite': suite, 'group': group_id, 'state': state,
             'smart_base': base, 'dfn': args.dfn, 'results': redact(results)}, indent=1).replace(secret, 'REDACTED') + '\n')
    return {'name': name, 'ok': ok, 'state': state, 'counts': dict(counts), 'bad': bad, 'note': '', 'url': link}


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--smart-base', default=SHOW)
    p.add_argument('--dfn', default='101258', help='synthetic patient to choose')
    p.add_argument('--only', default=','.join(GROUPS), help='comma-separated: ' + ', '.join(GROUPS))
    p.add_argument('--out-dir', help='write one redacted JSON file per group here')
    p.add_argument('--timeout-seconds', type=int, default=900, help='per group')
    args = p.parse_args()
    names = [n for n in args.only.split(',') if n]
    unknown = [n for n in names if n not in GROUPS]
    if unknown:
        p.error(f'unknown group: {unknown}')
    secret = client_secret(args.smart_base)
    # Inferno matches an EHR launch by issuer within a suite, so one suite runs one group at a time.
    lanes = [[n for n in names if GROUPS[n][0] == s] for s in ('smart_stu2_2', 'smart')]

    def lane(items):
        out = []
        for n in items:
            try:
                r = run(n, args, secret)
            except Exception as exc:  # one broken group must not hide the others
                r = {'name': n, 'ok': False, 'state': 'script-error', 'counts': {}, 'bad': [], 'note': str(exc), 'url': ''}
            print(f"smart {'PASS' if r['ok'] else 'FAIL'} {n} state={r['state']} {r['counts']} {r['note']} {r['url']}", flush=True)
            for b in r['bad']:
                print('   ', *b, flush=True)
            out.append(r['ok'])
        return out
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        oks = [ok for part in pool.map(lane, lanes) for ok in part]
    print(f'smart {sum(oks)}/{len(oks)} groups passed')
    return 0 if oks and all(oks) else 1


if __name__ == '__main__':
    sys.exit(main())
