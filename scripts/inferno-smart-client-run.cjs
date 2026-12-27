#!/usr/bin/env node
/* Test reHMP as a SMART client against the public hosted Inferno.
 *
 * Inferno (suite smart_client_stu2_2, public client) plays the SMART and FHIR
 * server. A headless browser opens reHMP's real CPRS page, clicks Sign in, and
 * reHMP's own code does discovery, PKCE, token exchange and the chart reads.
 *
 * reHMP is taken from git (REHMP_REF), not from the working folder. The one
 * addition is an "inferno" entry in its list of SMART targets, made in a
 * temporary copy. The page is served on this computer only: Inferno sends the
 * browser back to https://localhost, so nothing has to be hosted.
 *
 * One allowance: Inferno's simulated FHIR server answers 405 to the browser's
 * CORS permission check (OPTIONS), so no browser app can read from it as is.
 * The test browser answers that check itself. The real requests go to Inferno
 * unchanged, and Inferno grades those.
 *
 *   ./scripts/inferno-smart-client-run.cjs
 *   ./scripts/inferno-smart-client-run.cjs --out-dir 2026/scorecards/inferno/nightly-smart-client
 *
 * Exit 1 unless all five tests pass. No secret is used; saved results hold no tokens.
 */
const { execFileSync } = require('child_process');
const fs = require('fs'), https = require('https'), os = require('os'), path = require('path');

const ROOT = path.resolve(__dirname, '..');
const REHMP = process.env.REHMP_REPO || path.join(os.homedir(), 'work/vista-stack/rehmp');
const REF = process.env.REHMP_REF || 'smart-client-wip';
const PW = process.env.PLAYWRIGHT_MODULE || path.join(os.homedir(), 'tmp-playwright/node_modules/playwright');
const INFERNO = 'https://inferno.healthit.gov/suites';
const SUITE = 'smart_client_stu2_2';
const FHIR = `${INFERNO}/custom/${SUITE}/fhir`;
const EXPECTED = 5;
const at = process.argv.indexOf('--out-dir');
const OUT = at > 0 ? path.resolve(process.argv[at + 1]) : '';
const git = (...a) => execFileSync('git', ['-C', REHMP, ...a], { maxBuffer: 1 << 28 });
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function api(method, url, body) {
  const res = await fetch(`${INFERNO}/api${url}`, {
    method, headers: { 'Content-Type': 'application/json' }, signal: AbortSignal.timeout(60000),
    body: body && JSON.stringify(body),
  });
  if (!res.ok) throw new Error(`Inferno ${method} ${url}: HTTP ${res.status}`);
  return res.json();
}
async function until(run, states) {
  for (const end = Date.now() + 120000; Date.now() < end; await sleep(2000)) {
    const { status } = await api('GET', `/test_runs/${run}`);
    if (states.includes(status)) return status;
  }
  throw new Error(`Inferno run ${run} did not reach: ${states.join(' or ')}`);
}

function serve(tmp, target) {
  git('archive', '-o', path.join(tmp, 'ui.tar'), REF, 'ehmp-ui/rehmp-smart-client', 'ehmp-ui/rehmp-cprs-demo');
  execFileSync('tar', ['xf', 'ui.tar'], { cwd: tmp });
  execFileSync('openssl', ['req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '2', '-subj', '/CN=localhost',
    '-keyout', path.join(tmp, 'key.pem'), '-out', path.join(tmp, 'cert.pem')], { stdio: 'ignore' });
  const ui = path.join(tmp, 'ehmp-ui');
  const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml' };
  const server = https.createServer({ key: fs.readFileSync(path.join(tmp, 'key.pem')), cert: fs.readFileSync(path.join(tmp, 'cert.pem')) }, (req, res) => {
    let p = decodeURIComponent(new URL(req.url, 'https://localhost').pathname);
    p = p.startsWith('/demos/cprs/') ? p.replace('/demos/cprs/', '/rehmp-cprs-demo/')
      : p.startsWith('/demos/rehmp-smart-client/') ? p.replace('/demos/', '/') : `/rehmp-smart-client${p}`;
    if (p.endsWith('/')) p += 'index.html';
    const file = path.join(ui, path.normalize(p));
    if (!file.startsWith(ui + path.sep) || !fs.existsSync(file) || !fs.statSync(file).isFile()) return res.writeHead(404).end();
    res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' });
    res.end(fs.readFileSync(file));
  });
  return new Promise((ok, bad) => server.on('error', bad).listen(0, '127.0.0.1', () => {
    const origin = `https://localhost:${server.address().port}`;
    fs.appendFileSync(path.join(ui, 'rehmp-smart-client/config.js'),
      `\nsmartTargets.inferno = ${JSON.stringify({ label: 'Inferno', config: { ...target, redirectUri: `${origin}/` } })};\n`);
    ok({ server, origin });
  }));
}

async function main() {
  const { chromium } = require(PW);
  const commit = git('rev-parse', '--short', REF).toString().trim();
  const clientId = `rehmp-smart-client-${Date.now().toString(36)}`; // Inferno finds the session by this
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'rehmp-inferno-'));
  let server, browser, session = '', problem = '', screen = '', results = [];
  const reads = [];
  const url = () => `${INFERNO}/${SUITE}/${session}`;
  try {
    const site = await serve(tmp, {
      fhirBaseUrl: FHIR, clientId,
      scope: 'launch/patient openid fhirUser patient/*.rs',
    });
    server = site.server;
    session = (await api('POST', '/test_sessions', {
      test_suite_id: SUITE, suite_options: [{ id: 'client_type', value: 'SMART,authorization_code,public' }],
    })).id;
    console.log(`SESSION_URL=${url()}`);
    const start = (group, inputs) => api('POST', '/test_runs', {
      test_session_id: session, test_group_id: `${SUITE}-${group}`,
      inputs: Object.entries({ client_id: clientId, smart_redirect_uris: `${site.origin}/`, smart_launch_urls: '', ...inputs })
        .map(([name, value]) => ({ name, value })),
    });
    await until((await start('smart_client_registration_alp', {})).id, ['done']);
    const patient = { resourceType: 'Patient', id: 'example', name: [{ family: 'Chalmers', given: ['Peter', 'James'] }], gender: 'male', birthDate: '1974-12-25' };
    const access = (await start('smart_client_access', {
      fhir_read_resources_bundle: JSON.stringify({ resourceType: 'Bundle', entry: [{ resource: patient }] }),
      fhir_user_relative_reference: 'Patient/example', launch_context: JSON.stringify({ patient: 'example' }),
      echoed_fhir_response: JSON.stringify({ resourceType: 'Bundle', type: 'searchset', total: 0 }), // for the chart searches
    })).id;
    if (await until(access, ['waiting', 'done']) === 'waiting') {
      browser = await chromium.launch();
      const page = await (await browser.newContext({ ignoreHTTPSErrors: true })).newPage();
      page.setDefaultTimeout(60000);
      // While requests are routed, Playwright answers their CORS permission checks.
      await page.route(`${FHIR}/**`, (route) => route.continue());
      page.on('response', (res) => {
        const req = res.request();
        if (req.url().startsWith(`${FHIR}/`) && req.headers().authorization) reads.push(res.status());
      });
      try {
        await page.goto(`${site.origin}/demos/cprs/?smart=inferno`);
        await page.click('#smart-launch-btn:not([disabled])');
        await page.waitForFunction(() => {
          const text = document.querySelector('#status-message')?.textContent || '';
          return /^Read /.test(text) || (/[?&]smart=inferno$/.test(location.href) && /fail|error|HTTP \d/i.test(text));
        });
        screen = `${await page.textContent('#page-title')} | ${await page.textContent('#status-message')}`.replace(/\s+/g, ' ').trim();
        if (!/Chalmers/i.test(screen)) problem = 'the test patient did not appear on the reHMP screen';
      } catch (e) {
        const status = await page.textContent('#status-message').catch(() => '');
        problem = `reHMP did not finish: ${String(e.message).split('\n')[0]} (screen: ${status})`;
      }
      // Let Inferno grade what it received, even if reHMP stopped part-way.
      await fetch(`${INFERNO}/custom/${SUITE}/resume_pass?token=${encodeURIComponent(clientId)}`, { signal: AbortSignal.timeout(60000) });
      await until(access, ['done']);
    }
    results = (await api('GET', `/test_sessions/${session}/results`)).filter((r) => r.test_id)
      .map((r) => ({ test_id: r.test_id, result: r.result, result_message: r.result_message || '' }));
  } catch (e) {
    problem = problem || e.message;
  } finally {
    await browser?.close();
    server?.close();
    server?.closeAllConnections();
    fs.rmSync(tmp, { recursive: true, force: true });
  }
  const n = (k) => results.filter((r) => r.result === k).length;
  const passed = !problem && results.length === EXPECTED && n('pass') === EXPECTED;
  const summary = `smart-client pass=${n('pass')} fail=${n('fail')} error=${n('error')} skip=${n('skip')} n=${results.length} rehmp=${commit} session=${session ? url() : 'none'}`;
  results.forEach((r) => console.log(`  [${r.result}] ${r.test_id.split('-').pop()} ${r.result_message}`));
  if (screen) console.log(`reHMP screen: ${screen}`);
  if (reads.length) console.log(`signed-in reads: ${reads.length}, HTTP ${[...new Set(reads)].join(', ')}`);
  if (problem) console.log(`PROBLEM ${problem}`);
  if (OUT) {
    fs.mkdirSync(OUT, { recursive: true });
    const day = new Date().toISOString().slice(0, 10);
    fs.writeFileSync(path.join(OUT, `${day}-rehmp.json`), `${JSON.stringify({ day, suite: SUITE, session_id: session, session_url: session ? url() : '', rehmp_commit: commit, passed, problem, results }, null, 2)}\n`);
    fs.writeFileSync(path.join(OUT, `${day}-rehmp.md`), `# reHMP SMART client on Inferno, ${day}\n\n- Result: **${passed ? 'PASS' : 'FAIL'}**\n- Inferno page: ${session ? url() : 'none'}\n- reHMP commit: \`${commit}\`\n- The test browser answered the CORS permission check that Inferno's simulated server rejects.\n${problem ? `- Problem: ${problem}\n` : ''}\n| Test | Result |\n| --- | --- |\n${results.map((r) => `| ${r.test_id.split('-').pop()} | ${r.result} |`).join('\n')}\n`);
  }
  console.log(summary);
  process.exitCode = passed ? 0 : 1;
}
main().catch((e) => { console.log(`smart-client pass=0 PROBLEM ${e.message}`); process.exitCode = 1; });
