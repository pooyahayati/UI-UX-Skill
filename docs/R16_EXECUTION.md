# R16 audit remediation

## Authority

On 2026-12-13 the owner requested R16.1 through R16.7 in order, superseding
the audit-only restriction for these seven corrections. This record covers
local implementation and verification against base `77b0e9d`. The subsequent
[3.7.2 delivery decision](releases/3.7.2.md#authority) adds merge, publication
and local installation. Product deployment remains outside this scope. The [roadmap](../ROADMAP.md#r16-audit-remediation)
tracks completion. The portable design workflow, product routing and dependencies
remain unchanged.

## R16.1

The [preparer](../scripts/prepare_eval_run.py) exports a restricted evaluator
tree with only the case prompt and named raw files. Reviewer metadata stays in
the parent. Reviewed inline scoring annotations are removed on copy. Source
bytes, product changes and executable baseline identities stay intact.
[Preparation tests](../scripts/test_sample_inputs.py) inspect all 114 cases,
including prompt-only inputs, the missing-image case without an alternate
image, existing-output preservation and unknown files.
Give the model access only to the evaluator tree and candidate Skill. Earlier
scores are historical. No model was rerun or scored here.

## R16.2

The [field tests](../evals/wordpress-settings/test_validation.cjs) exercise real
handlers including delayed errors. [Browser checks](../evals/wordpress-settings/test_r16_browser.cjs)
on isolated WordPress 7.1.3 and 6.8 hosts confirmed email retention and
replace/keep/remove payloads. The server independently ignores inactive
legacy values. The client keeps reconciliation state local. Explicit reset
still restores section defaults.

## R16.3

The [runtime](../evals/fixtures/runtime-appearance/README.md) issues a
session-scoped receipt for a preview matching the saved revision. The owner
still confirms separately. The [HTTP suite](../scripts/test_runtime_appearance.py)
covers absent, wrong, cross-session and stale receipts. A [browser exercise](../scripts/test_runtime_recovery_browser.mjs)
held startup, interrupted previews, retried and checked an acknowledged write
during failed refresh. The runner waits for the dialog close event before
checking focus and confirmed writes. A held post-save response reproduced a
disabled return target. Focus now returns when the trigger is enabled, unless
the user has selected another target. The [handler tests](../scripts/test_runtime_recovery.mjs)
cover both choices. Peer conflicts, rollback and other-tenant isolation also
passed against a disposable store.

## R16.4

The [browser report](../evals/r16/icons/runtime.json) records 18 observations
including degraded HTTP 200 responses, missing geometry, incompatible policy,
private preview separation, actual browser cache restores and successful
recovery. [Validation](../scripts/r15_evaluation.py) checks this run, the
[changed R15 producer sources](../evals/r16/r15-runtime-source/) and the
preserved R14 record separately. The prepared icon pairs are checked against
the Python catalog. The optional provider was verified from the pinned local
package and bundle outside source. Mobile measurements used browser emulation.

## R16.5

The [WordPress evidence](../evals/wordpress-settings/evidence/r16/) includes
11 discovery, 9 validation and 21 regression observations on synthetic hosts.
The host admin language and owned UI language are recorded separately.
Fourteen Persian views use real custom glyphs on the heading and introductory
text. The owned Persian styles explicitly request weights 700 and 400.
The old D07 label probes could not establish both weights. Historical reports
are preserved with their [original runners](../evals/wordpress-settings/evidence/r13/runners/).
The current [contract checks](../evals/wordpress-settings/test_r13_evidence.py)
reject duplicate outcomes, missing or contradictory font data, changed
producers and mismatched fixture sources. Report filenames retain their
original suite names. The R16 folder and hashes identify the new runs.
Recorded Git HEAD is the base checkout and fixture hashes cover local changes.

## R16.6

The [Material validator](../scripts/validate_material_sample.py) matches the
declared HTML root, language, direction, theme and exact sample/handbook IDs.
[Tests](../scripts/test_material_sample.py) isolate hypothetical derived pages
in temporary folders. The checked-in sample remains an unapproved primary
proposal. Metadata cannot grant rollout permission.

## R16.7

The [release guard](../scripts/release_guard.py) verifies the checkout, main
ancestry and remote tag target. An absent release and a failed lookup have
separate outcomes. Existing releases are skipped. Only main may create a
missing tag without forcing an update. [Tests](../scripts/test_release_guard.py)
use disposable Git remotes, annotated and lightweight tags and simulated
GitHub responses. These tests run without publishing. See the GitHub documentation for
[release lookup](https://docs.github.com/en/rest/releases/releases#get-a-release-by-tag-name)
and [tag verification](https://cli.github.com/manual/gh_release_create).

## Pre-release verification

The local validation run covered 44 commands, including seven JavaScript suites.
Of 298 Python test executions, 294 passed on Windows. The four symbolic-link
tests skipped on Windows passed in a Linux container with the source mounted
read-only. Both test archives passed integrity, version, checksum and resource
routing checks. The local Skill validator passed. The separate
[3.7.2 delivery record](releases/3.7.2.md) covers the release checks, hosted
CI, public downloads and managed installation. No model evaluation was repeated.
