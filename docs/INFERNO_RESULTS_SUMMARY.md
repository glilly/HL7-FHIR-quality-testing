# Inferno results summary

One page for what we tested, on which server, the score, and where to see it.
All patients are synthetic.

The US Quality Core, US Core 6.1.0 and SMART client rows are updated by our
nightly run. A row is replaced only by a newer run in which every test passed.

| Test suite | Server | Run date (UTC) | Pass | Fail | Error | Skip | Results |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| US Quality Core v0.5.0 | showfhir | 2026-12-30 | 441 | 0 | 0 | 0 | [Inferno](https://inferno.healthit.gov/suites/us_quality_core_v050/aUAiTsE9LEe) |
| US Quality Core v0.5.0 | iris2 | 2026-12-31 | 441 | 0 | 0 | 0 | [Inferno](https://inferno.healthit.gov/suites/us_quality_core_v050/6Yig4jUNvHW) |
| US Core 6.1.0 FHIR API | showfhir | 2026-12-31 | 453 | 0 | 0 | 0 | [Inferno](https://inferno.healthit.gov/suites/us_core_v610/52zmI8ZH2dt) |
| SMART App Launch STU2.2, server | showfhir | 2026-12-25 | 77 | 0 | 0 | 0 | [four pages, below](#3-smart-app-launch-server) |
| SMART App Launch STU2.2, server | iris2 | 2026-12-27 | 77 | 0 | 0 | 0 | [Inferno](https://inferno.healthit.gov/suites/smart_stu2_2/hByEuwoSIO0) |
| SMART App Launch STU1, server | showfhir | 2026-12-25 | 50 | 0 | 0 | 0 | [two pages, below](#3-smart-app-launch-server) |
| SMART App Launch STU1, server | iris2 | 2026-12-25 | 50 | 0 | 0 | 0 | [below](#3-smart-app-launch-server) |
| SMART App Launch STU2.2, client | reHMP (the app under test) | 2026-12-31 | 5 | 0 | 0 | 0 | [Inferno](https://inferno.healthit.gov/suites/smart_client_stu2_2/dkVCmYtt6lq), [note below](#4-smart-app-launch-client-rehmp) |

**Run dates** are the UTC dates Inferno recorded for each run, so an evening run
in the US shows the next day. Where the results have expired, the date comes
from our saved scorecard.

**How to read the scores.** Counts are individual tests. Older reports and the
nightly mail also count each group of tests as a row, so the same runs appear
there as 501 (US Quality Core) and 505 (US Core). The full-score runs in this
table are complete runs of the named groups.

**Checked:** on December 27 (UTC) the counts and dates for every hosted run
listed with a pass count here were read back from Inferno and matched our saved
results, except the devfhir runs, as noted.

**Links age.** Inferno no longer returns results for our runs from
mid-October and earlier. The page opens but is empty. Runs from October 26
on still show. Use a fresh link when submitting.

## Servers

| Name | FHIR base | SMART FHIR base | Test patient IDs |
| --- | --- | --- | --- |
| showfhir (VistA) | `https://showfhir.vistaplex.org/fhir` | `https://showfhir.vistaplex.org/smart/fhir` | 101258 to 101291 |
| iris2 (VistA on IRIS) | `https://iris2.vistaplex.org/fhir` | `https://iris2.vistaplex.org/smart/fhir` | 190 to 223 |
| devfhir (VistA) | `https://devfhir.vistaplex.org/fhir` | not tested | see each run |

## 1. US Quality Core

Inferno suite: US Quality Core Server v0.5.0, FHIR API group.

| Server | Run date (UTC) | Pass | Fail | Error | Skip | Inferno page |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| showfhir | 2026-12-30 | 441 | 0 | 0 | 0 | [aUAiTsE9LEe](https://inferno.healthit.gov/suites/us_quality_core_v050/aUAiTsE9LEe) |
| iris2 | 2026-12-31 | 441 | 0 | 0 | 0 | [6Yig4jUNvHW](https://inferno.healthit.gov/suites/us_quality_core_v050/6Yig4jUNvHW) |
| devfhir | 2026-10-14 | 409 | 0 | 0 | 29 | results expired; [saved scorecard](../2026/scorecards/inferno/usquality-v050-fhirdev-fhir-zz-20261014-pass4.json) |

The nightly run alternates between showfhir and iris2. Not every night was clean:

- iris2 scored 435 pass, 1 fail, 5 skip on December 17, 19, 21 and 23, then
  full marks on December 25.
- A second showfhir run on December 24 stalled in Inferno and never finished.
  The complete run that night is the one linked above.

**Replicate it:**

1. Open <https://inferno.healthit.gov/test-kits/us-quality-core/>, choose the
   v0.5.0 server suite, and run the FHIR API group.
2. Enter the server's FHIR base and its patient IDs, comma-separated, from the
   Servers table. No sign-in is needed.

Or from this repo:

```bash
INFERNO_ROTATE_HOST=showfhir INFERNO_EVIDENCE_DIR=/tmp/inferno ./scripts/nightly-inferno-rotate.sh
INFERNO_ROTATE_HOST=iris2    INFERNO_EVIDENCE_DIR=/tmp/inferno ./scripts/nightly-inferno-rotate.sh
```

## 2. US Core FHIR API

Inferno suite: US Core Server v6.1.0, FHIR API group. The suite's own SMART
group was not part of these runs. SMART is tested separately in section 3.

| Server | Version | Run date (UTC) | Pass | Fail | Error | Skip | Inferno page |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| showfhir | 6.1.0 | 2026-12-31 | 453 | 0 | 0 | 0 | [52zmI8ZH2dt](https://inferno.healthit.gov/suites/us_core_v610/52zmI8ZH2dt) |
| showfhir (first full score) | 6.1.0 | 2026-11-10 | 453 | 0 | 0 | 0 | [2AdG5pwtA7Z](https://inferno.healthit.gov/suites/us_core_v610/2AdG5pwtA7Z) |
| devfhir | 6.1.0 | 2026-09-24 | 248 | 7 | 1 | 196 | results expired; [saved scorecard](../2026/scorecards/inferno/uscore-v610-fhirdev-20260924.md) |
| devfhir | 7.0.0 | 2026-09-24 | 248 | 10 | 1 | 261 | results expired; [saved scorecard](../2026/scorecards/inferno/uscore-v700-fhirdev-20260924.md) |

- **showfhir is the only server with a full US Core score.** It has passed
  every nightly run from November 29 through December 25.
- **iris2 has no full US Core run on record.** Its test patients do not carry
  all the examples the suite needs.
- The two devfhir runs also have one omitted test each.

**Replicate it:**

1. Open <https://inferno.healthit.gov/test-kits/us-core/>, choose v6.1.0, and
   run the FHIR API group.
2. Enter `https://showfhir.vistaplex.org/fhir` and patient IDs 101258 to
   101291, comma-separated. No sign-in is needed.

Or from this repo:

```bash
US_CORE_EVIDENCE_DIR=/tmp/inferno ./scripts/nightly-us-core-show.sh
```

## 3. SMART App Launch, server

Inferno plays the app and tests our authorization server. "Omit" is the
token-endpoint cross-origin check, which Inferno does not require for an app
that has a client secret.

### showfhir

| Suite | Group | Run date (UTC) | Pass | Fail | Error | Skip | Omit | Inferno page |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| STU2.2 | Standalone launch | 2026-12-25 | 25 | 0 | 0 | 0 | 1 | [bdYHsaat3M5](https://inferno.healthit.gov/suites/smart_stu2_2/bdYHsaat3M5) |
| STU2.2 | EHR launch | 2026-12-25 | 27 | 0 | 0 | 0 | 1 | [5vUFS4BfYw7](https://inferno.healthit.gov/suites/smart_stu2_2/5vUFS4BfYw7) |
| STU2.2 | Token introspection | 2026-12-25 | 15 | 0 | 0 | 0 | 1 | [2WVyk5hOFFc](https://inferno.healthit.gov/suites/smart_stu2_2/2WVyk5hOFFc) |
| STU2.2 | Backend services | 2026-12-25 | 10 | 0 | 0 | 0 | 0 | [5w2WhtNMfYl](https://inferno.healthit.gov/suites/smart_stu2_2/5w2WhtNMfYl) |
| STU1 | Standalone launch | 2026-12-25 | 24 | 0 | 0 | 0 | 0 | [30NbD7L94qC](https://inferno.healthit.gov/suites/smart/30NbD7L94qC) |
| STU1 | EHR launch | 2026-12-25 | 26 | 0 | 0 | 0 | 0 | [bvqZB4FDCvz](https://inferno.healthit.gov/suites/smart/bvqZB4FDCvz) |

### iris2

| Suite | Group | Run date (UTC) | Pass | Fail | Error | Skip | Omit | Inferno page |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | --- |
| STU2.2 | Standalone launch | 2026-12-27 | 25 | 0 | 0 | 0 | 1 | [hByEuwoSIO0](https://inferno.healthit.gov/suites/smart_stu2_2/hByEuwoSIO0) |
| STU2.2 | EHR launch | 2026-12-27 | 27 | 0 | 0 | 0 | 1 | [hByEuwoSIO0](https://inferno.healthit.gov/suites/smart_stu2_2/hByEuwoSIO0) |
| STU2.2 | Token introspection | 2026-12-27 | 15 | 0 | 0 | 0 | 1 | [hByEuwoSIO0](https://inferno.healthit.gov/suites/smart_stu2_2/hByEuwoSIO0) |
| STU2.2 | Backend services | 2026-12-27 | 10 | 0 | 0 | 0 | 0 | [hByEuwoSIO0](https://inferno.healthit.gov/suites/smart_stu2_2/hByEuwoSIO0) |
| STU1 | Standalone launch | 2026-12-25 | 24 | 0 | 0 | 0 | 0 | link held for review |
| STU1 | EHR launch | 2026-12-25 | 26 | 0 | 0 | 0 | 0 | link held for review |

The four STU2.2 groups were one run of the whole suite, so they share one page.
The client secret shown there was replaced right after the run and no longer
works.

**Replicate it on showfhir:**

- Test kit: <https://inferno.healthit.gov/test-kits/smart-app-launch/>
- FHIR base: `https://showfhir.vistaplex.org/smart/fhir`
- Discovery: <https://showfhir.vistaplex.org/smart/fhir/.well-known/smart-configuration>
- Start an EHR launch: <https://showfhir.vistaplex.org/smart/ehr-launch>
- Client ID `inferno-show` for the launch groups. Its test secret is shown in
  the inputs on the showfhir pages above. Backend services uses
  `inferno-backend`.
- When asked for a patient, enter an ID such as 101258.

Or run all six groups from this repo:

```bash
./scripts/inferno-smart-run.py --dfn 101258 --out-dir /tmp/smart
```

**On iris2,** use FHIR base `https://iris2.vistaplex.org/smart/fhir` and
patient 190. The launch groups need a client secret from us.

## 4. SMART App Launch, client (reHMP)

Here the roles are reversed: Inferno plays the server and tests the app.

| Suite | What was tested | Run date (UTC) | Pass | Fail | Error | Skip | Inferno page |
| --- | --- | --- | ---: | ---: | ---: | ---: | --- |
| SMART App Launch STU2.2 Client, public client | reHMP, commit `bf79b8d` | 2026-12-31 | 5 | 0 | 0 | 0 | [dkVCmYtt6lq](https://inferno.healthit.gov/suites/smart_client_stu2_2/dkVCmYtt6lq) |

reHMP's own chart page ran in a headless browser. It signed in with PKCE, sent
12 signed-in reads, and showed Inferno's test patient. There is no client secret.

**One allowance.** Before a web page may read from another site, the browser
asks that site for permission (a CORS preflight). Inferno's simulated FHIR
server answers that question with HTTP 405, so an ordinary browser stops there.
Our test browser answers the question itself; the sign-in and the reads still
go to Inferno, which grades them. Without the allowance the same run scores
[4 pass, 1 skip](https://inferno.healthit.gov/suites/smart_client_stu2_2/ffppPWhg33o).

**Replicate it** from this repo, with a clone of the `rehmp` repo, Node and
Playwright (see the settings at the top of the script):

```bash
./scripts/inferno-smart-client-run.cjs --out-dir /tmp/smart-client
```

## Not claimed

- **ONC (g)(10) certification suite:** one probe on showfhir on November 10,
  first group only: 4 pass, 4 fail, 43 skip
  ([page](https://inferno.healthit.gov/suites/g10_certification/2dHYeBHIZVl)).
  It ran before the SMART server existed and has not been repeated.
- **rpmsfhir and wvehr:** no full hosted Inferno run was found in the saved
  results.
- **US Core 7.0.0:** no full score on any server.
