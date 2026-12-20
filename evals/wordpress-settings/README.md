# WordPress settings evaluation

## R18 audit corrections

See the [local execution record](../../docs/R18_EXECUTION.md) and
[predeclared cases](R18_CASES.json). Run these checks from the repository root.

```sh
node evals/wordpress-settings/test_r18.cjs
node evals/wordpress-settings/test_discovery.cjs
python -B -X utf8 evals/wordpress-settings/test_r18_evidence.py
python -B -X utf8 scripts/test_material_sample.py
node scripts/test_runtime_recovery.mjs
```

For fresh browser observations follow the [isolated host instructions](../fixtures/wordpress-settings/README.md).
Set `WPS_R18=1` and use the exact disposable project names below. Run one
matrix at a time because they share loopback ports. Install the matching
official Persian admin language pack, bootstrap the administrator with
`--persian` and leave the second account in English. Use a fresh external
`WPS_EVIDENCE_DIR` per runner. The scripts reset synthetic settings. The
revocation check temporarily demotes the synthetic second administrator.

| Compose project | Host files | Browser runners in this directory |
| --- | --- | --- |
| `uiux-r18-audit` | `compose.yaml` and `compose.r17.yaml` | `r18_browser.cjs`, `run_discovery.cjs`, `run_validation.cjs`, `r17_checks.cjs 5`, `r17_zoom.cjs` |
| `uiux-r18-reg` | `compose.yaml` | `run_browser.cjs` |

Use the [R18 source record](../r18-source.json) to distinguish the local
candidate from 3.8.0. Preserve earlier evidence when re-running the suite.

## R17 WordPress Admin Design System

The [implementation record](../../docs/R17_EXECUTION.md) separates the
[before](evidence/r17/before/report.json) and [after](evidence/r17/after/report.json)
comparison from [native browser zoom](evidence/r17/native/report.json),
[interaction checks](evidence/r17/checks.json) and [package verification](evidence/r17/packages.json).
The [raw cases](R17_CASES.json) are separate from implementation notes,
answer reviews and browser results. Run one request per fresh context.

The [reviewed responses](r17-behavior.json) bind raw requests and answer
files to the extracted Skill. Use a fresh context with the verified candidate
and only the chosen request. The [execution review](../../docs/R17_EXECUTION.md#decision-review)
records the checks, observed limits and actual answers. The R17 evidence test
uses the existing result validator on this scoped inventory.

The separate [local diagnostic](r17-local-diagnostic.json) **failed** on
selected excerpts. It is not the independent acceptance run. To inspect its
two stateless requests, use [the offline prompt builder](r17_prompts.py).
Supply the exact product ID from the first response to the second call.
The stored diagnostic records model identity and parameters. The route and
answer limits were 40 and 1450 generated tokens. No inference is run in CI.

```sh
python -B -X utf8 evals/wordpress-settings/r17_prompts.py short
python -B -X utf8 evals/wordpress-settings/r17_prompts.py short --route wordpress-plugin
python -B -X utf8 evals/wordpress-settings/test_r17_evidence.py
```

The 6.8 and 7.1.3 compatibility reruns cover [discovery](evidence/r17/discovery/r12-browser-results.json),
[field ownership](evidence/r17/validation/r13-validation-results.json)
and [regressions](evidence/r17/browser/browser-results.json).
The [successor](../r17-source.json) binds the three changed guides, two runner
revisions and both plugin snapshots. The [R17 tests](test_r17_evidence.py)
check accepted records offline. They cannot rerun a model or browser.

## R16 historical evidence

The [R16 reports](evidence/r16/) cover discovery, validation and regression
on the [bounded fixture successor](r16-fixture-delta.json). The runners use the
isolated `uiux-r16-wps` Compose project. See the [reproduction steps](../fixtures/wordpress-settings/README.md).
Persian captures check rendered glyphs on the heading and introductory text.
The R12/R13 discovery D07 label probes established font availability and the
recorded faces only. They did not prove regular body text on those four screens.
The [original runners](evidence/r13/runners/) remain bound to historical results.

## R13 historical evidence

The [R13 execution record](../../docs/R13_EXECUTION.md) separates error-ownership
runtime checks, evidence-validator mutations and independent guidance responses.
The [roadmap](../../ROADMAP.md#r13-audit-remediation) is the live acceptance ledger.

- [Error ownership](evidence/r13/validation/r13-validation-results.json): nine
  real-admin observations across both declared hosts and narrow Persian RTL.
- [Discovery/workspace](evidence/r13/discovery/r12-browser-results.json) and
  [legacy regression](evidence/r13/regression/r13-regression-results.json): fresh
  R13 fixture runs using the unchanged existing runners. The legacy raw report is
  retained next to its labelled metadata wrapper. Guide hashes remain the actual
  runtime-run inputs; later prose corrections are covered by model responses.
- [Stage-three responses](r13-stage3-behavior.json) and
  [stage-four responses](r13-stage4-behavior.json): isolated raw requests, exact
  candidate/output bindings and lead review. [Additional raw cases](R13_CASES.md)
  cover operational-only routing and the distinct theme gates.
- [Fixture successor](r13-fixture-delta.json) changes only App error ownership;
  original WPS/R11/R12 reports and images remain historical, unchanged.

```sh
python -B -X utf8 evals/wordpress-settings/test_contracts.py
python -B -X utf8 evals/wordpress-settings/test_r13_evidence.py
python -B -X utf8 evals/wordpress-settings/test_r13_behavior.py
node evals/wordpress-settings/test_validation.cjs
```

Full-report acceptance checks completion, scope, omissions, real-browser methods,
source/runner identity, supported host/control compatibility and the required
capture matrix. The legacy producer has its own schema; it cannot be promoted to
a complete discovery report. CI validates saved evidence, not live model/browser
behavior or owner approval.

## Historical R12 evidence

The [R12 execution record](../../docs/R12_EXECUTION.md) separates Skill decisions,
rendered synthetic-host checks and independent task observation. No customer
approval, human usability benchmark or production rollout is implied.

| Evidence | Scope |
| --- | --- |
| [Raw requests](R12_CASES.md) · [reviewed responses](r12-behavior-results.json) | Five fresh-context design decisions; actual outputs in `r12-outputs/`, ten lead-reviewed criteria. |
| [Raw administrator task](R12_TASK.md) · [actual UI report](r12-task/report.md) · [source-bound review](r12-task-result.json) | Fresh evaluator found/corrected settings from the interface, retained drafts and verified reload persistence; limitations and one automation wrong turn are explicit. |
| [Discovery/workspace runtime](evidence/r12-browser-results.json) | Eleven real-admin observations, exact source/runner and screenshot bindings, WordPress 6.8/7.1.3. |
| [Legacy regression runtime](evidence/r12-regression-results.json) | Twenty-one fresh observations from the unchanged runner, including two-admin conflict and permission/nonce/secret recovery. |
| [Exact-parent successor](r12-source-fixture-delta.json) | Only three portable guides and five fixture paths; WPS/R11 parent records remain unchanged. |
| [Refreshed S04](../ui-foundations/outputs/S04-r12.md) · [suite successor](../ui-foundations/r12-result.json) | One fresh affected response; twelve unchanged historical responses keep their original bindings. |

Selected R12 captures: [settings desktop](evidence/r12-discovery-current-fa-1440.png),
[settings narrow](evidence/r12-discovery-current-fa-390.png),
[reports desktop](evidence/r12-workspace-current-fa-1440.png),
[details narrow](evidence/r12-workspace-detail-current-fa-390.png).
Dark mode and a fully English host were not exercised; English plugin content
inside the supported host is a separate compatibility check.

```sh
python -B -X utf8 evals/wordpress-settings/test_contracts.py
python -B -X utf8 evals/wordpress-settings/test_r12_behavior.py
node evals/wordpress-settings/test_discovery.cjs
```

These commands protect retained evidence/invariants. They do not replace fresh
model or browser execution when the bound behavior changes.

## Historical WPS evidence

Raw inputs are in [briefs](../fixtures/wordpress-settings/briefs.json); required
outcomes are in the [plan](../../docs/WORDPRESS_SETTINGS_ROADMAP.md#planned-acceptance-scenarios).
The [execution record](EXECUTION.md) keeps actual evidence and limitations.

Protected Skill content is bound to [the pre-edit baseline](baseline.json). Hashes
use canonical UTF-8 Git content (CRLF normalized to LF), so a checkout line-ending
conversion is not a behavioral change. Version-only release metadata is separate.

Dedicated structural/regression command: `python -B -X utf8 evals/wordpress-settings/test_contracts.py`.
Real-admin specimen/browser commands are documented in the [runnable fixture](../fixtures/wordpress-settings/README.md).
The structural gate does not prove model decisions, rendering or WordPress runtime
behavior. No new independent agent/session is authorized by these artifacts.

[RESULTS.json](RESULTS.json) binds the nineteen accepted outcomes to their methods,
candidate content hashes and package comparison. [Source review](SOURCE_REVIEW.md)
and [actual browser observations](evidence/browser-results.json) remain distinct.

Selected real-admin captures: [simple desktop](evidence/persian-simple-1440.png),
[simple narrow](evidence/persian-simple-390.png), [multi-topic desktop](evidence/persian-multi-1440.png),
[multi-topic narrow](evidence/persian-multi-390.png), [reset dialog](evidence/persian-reset-dialog-390.png),
and [200% owned-surface CSS zoom stress](evidence/persian-zoom-200.png).
These are synthetic engineering evidence, not production design approval.

Release evidence: [local candidate checks](RELEASE_CANDIDATE.json) and
[actual published v3.4.0 downloads](RELEASE_PUBLISHED.json). Their archive hashes
are kept separate; canonical content, versions and source/tag binding were verified.
