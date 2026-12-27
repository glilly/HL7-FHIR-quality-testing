#!/usr/bin/env python3
"""Put tonight's fully passing Inferno runs on docs/INFERNO_RESULTS_SUMMARY.md.

  ./scripts/update-results-summary.py --page docs/INFERNO_RESULTS_SUMMARY.md RUN.json ...

RUN.json is a saved nightly run (US Quality Core, US Core, or the SMART client).
Only its session id is trusted: the results are read back from Inferno, since
that is what a reader of the link will see. A row changes only if the run

  - finished, and every test passed (a test Inferno marks "omit" is allowed),
  - has at least as many passes as the row it replaces, so a partial run
    cannot take over, and is newer than it,
  - is on an Inferno page that holds no client secret, password or private key.

Anything else leaves the page alone and is only printed, for the nightly mail.
Exit 0 when every run was handled, including runs left off; 1 on a problem.
"""
import argparse, collections, json, pathlib, re, sys, urllib.request

INFERNO = 'https://inferno.healthit.gov/suites'
QC, CORE, CLIENT = 'us_quality_core_v050', 'us_core_v610', 'smart_client_stu2_2'
# (suite, server): its row in the top table, then its row in the detail section
TOP = '# Inferno results summary'
ROWS = {
    (QC, 'showfhir'): [(TOP, '| US Quality Core v0.5.0 | showfhir |'), ('## 1.', '| showfhir |')],
    (QC, 'iris2'): [(TOP, '| US Quality Core v0.5.0 | iris2 |'), ('## 1.', '| iris2 |')],
    (CORE, 'showfhir'): [(TOP, '| US Core 6.1.0 FHIR API | showfhir |'), ('## 2.', '| showfhir | 6.1.0 |')],
    (CLIENT, 'rehmp'): [(TOP, '| SMART App Launch STU2.2, client |'), ('## 4.', '| SMART App Launch STU2.2 Client, public client |')],
}
HOSTS = {'https://showfhir.vistaplex.org/fhir': 'showfhir', 'https://iris2.vistaplex.org/fhir': 'iris2'}
SECRET = re.compile(r'secret|password|private_key|authorization_header|bearer|_token$', re.I)


class Hold(Exception):
    """A reason to leave the page as it is."""


def get(path):
    with urllib.request.urlopen(f'{INFERNO}/api{path}', timeout=100) as resp:
        return json.load(resp)


def holds_secret(node, key=''):
    """True when a named secret has a value anywhere in the session's inputs."""
    if isinstance(node, str) and node[:1] in ('{', '['):
        try:
            node = json.loads(node)
        except ValueError:
            pass
    if isinstance(node, dict):
        name = str(node.get('name') or '')
        return (bool(SECRET.search(name)) and bool(node.get('value'))) or any(holds_secret(v, k) for k, v in node.items())
    if isinstance(node, list):
        return any(holds_secret(v, key) for v in node)
    return bool(node) and bool(SECRET.search(key))


def read_run(path):
    d = json.loads(pathlib.Path(path).read_text())
    suite, sid = d.get('test_suite_id') or d.get('suite') or '', d.get('session_id') or ''
    who = 'rehmp' if suite == CLIENT else HOSTS.get(d.get('url'), '')
    if (suite, who) not in ROWS:
        raise Hold(f'{suite or "unknown suite"} on {who or "unknown server"} has no row on the page')
    if not re.fullmatch(r'[A-Za-z0-9]{6,20}', sid):
        raise Hold(f'{suite} {who}: no Inferno session')
    saved = collections.Counter(r.get('result') for r in d.get('results') or [])
    state = str((d.get('status') or {}).get('status') or '')
    if d.get('passed') is False or set(saved) - {'pass', 'omit'} or (state and state != 'done'):
        raise Hold(f'{suite} {who}: not 100% pass, page unchanged')
    if get(f'/test_sessions/{sid}')['test_suite']['id'] != suite:
        raise Hold(f'{suite} {who}: the Inferno page is for another suite')
    latest = {}
    for r in sorted(get(f'/test_sessions/{sid}/results'), key=lambda r: r['created_at']):
        if r.get('test_id'):
            latest[r['test_id']] = r
    n = collections.Counter(r['result'] for r in latest.values())
    if not n['pass'] or set(n) - {'pass', 'omit'}:
        raise Hold(f'{suite} {who}: Inferno does not show 100% pass, page unchanged')
    if holds_secret(get(f'/test_sessions/{sid}/session_data')):
        raise Hold(f'{suite} {who}: that Inferno page holds a secret, not linked')
    commit = str(d.get('rehmp_commit') or '')
    return dict(suite=suite, who=who, sid=sid, passes=n['pass'], url=f'{INFERNO}/{suite}/{sid}',
                date=min(r['created_at'] for r in latest.values())[:10],
                commit=commit if re.fullmatch(r'[0-9a-f]{7,40}', commit) else '')


def find(lines, section, start):
    inside, hits = False, []
    for i, line in enumerate(lines):
        if line.startswith('#') and not line.startswith('###'):
            inside = line.startswith(section)
        if inside and line.startswith(start):
            hits.append(i)
    if len(hits) != 1:
        raise ValueError(f'expected one row starting "{start}" under "{section}", found {len(hits)}')
    return hits[0]


def update(text, run):
    """Return the page with this run's rows replaced, or raise Hold."""
    lines = text.split('\n')
    at = [find(lines, *key) for key in ROWS[run['suite'], run['who']]]
    label = f"{run['suite']} {run['who']}"
    for i in at:
        m = re.search(r'\| (\d{4}-\d\d-\d\d) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (.*) \|$', lines[i])
        if not m:
            raise ValueError(f'row not understood: {lines[i][:80]}')
        date, passes, fail, error, skip, links = m.groups()
        if f"/{run['sid']})" in links:
            raise Hold(f'{label}: already on the page')
        if date > run['date']:
            raise Hold(f'{label}: the page has a newer run ({date})')
        if (fail, error, skip) == ('0', '0', '0') and run['passes'] < int(passes):
            raise Hold(f"{label}: only {run['passes']} tests passed, the page has {passes}; page unchanged")
        shown = 'Inferno' if i == at[0] else run['sid']
        links = re.sub(r'\[[^\]]*\]\([^)]*\)', f"[{shown}]({run['url']})", links, count=1)
        head = lines[i][:m.start()]
        if run['commit']:
            head = re.sub(r'commit `[0-9a-f]+`', f"commit `{run['commit']}`", head)
        lines[i] = f"{head}| {run['date']} | {run['passes']} | 0 | 0 | 0 | {links} |"
    return '\n'.join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--page', required=True)
    p.add_argument('runs', nargs='*')
    args = p.parse_args()
    page = pathlib.Path(args.page)
    before = text = page.read_text()
    rc, notes = 0, []
    for path in args.runs:
        try:
            run = read_run(path)
            text = update(text, run)
            notes.append(f"{run['suite']} {run['who']}: now {run['passes']} pass, {run['date']}")
        except Hold as why:
            notes.append(str(why))
        except Exception as exc:  # leave this row alone and say so; the others still count
            rc = 1
            notes.append(f'{pathlib.Path(path).name}: PROBLEM {type(exc).__name__}: {str(exc)[:150]}')
    if text != before:
        page.write_text(text)
    print('results-page ' + ('updated. ' if text != before else 'unchanged. ') + '; '.join(notes or ['no runs tonight']))
    return rc


if __name__ == '__main__':
    sys.exit(main())
