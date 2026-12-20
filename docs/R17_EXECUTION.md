# R17 execution and acceptance

## Authority

On 2026-12-20 the owner requested R17.1 through R17.7 in order, including tests
and a report after each stage. This supersedes [planning only](R17_WORDPRESS_ADMIN_DESIGN_SYSTEM.md#authority)
for local Skill changes, synthetic fixtures, verification and evidence. It
did not include delivery or product UI approval. The subsequent
[3.8.0 decision](releases/3.8.0.md#authority) extends the scope to delivery.
The [roadmap](../ROADMAP.md#r17-wordpress-admin-design-system) owns progress.

## Comparison protocol

Freeze before changing the plugin at 6bdf174. Use dedicated local containers,
PHP 8.3, the same browser and no throttling. Compare 6.8 and 7.2, the
[current release](https://wordpress.org/download/releases/) at review time.
Keep the 7.1.3 compatibility regression separately. Five independent cache-off
page loads per host and pattern, same synthetic administrator and data,
1440 × 1000 Persian. Measure same-origin requests through ready plus fonts
and two frames, transferred script/style bytes, navigation to enabled control
and input to visible callback result. Compare medians. Allow up to two extra
requests, 16 KiB script/style growth per pattern, 250 ms additional ready time
and 50 ms additional search time. Attribute growth. These are fixture budgets.

Check saved notification after reload, find and save the callback while keeping
another edit, and inspect a failed sync and return. Record missing baseline
capabilities as incomplete. Reuse an existing report for the comparable list
round trip. Separate new failure coverage from the fixed two-report sample.
Count deliberate inputs, selections, clicks and keyboard actions, excluding
setup, assertions and verification reloads. Script timings describe automation.
No inference about human speed. Preserve the light-only fixture contract.

## R17.1

2026-12-20 · Measured the [unmodified plugin](../evals/wordpress-settings/evidence/r17/before/report.json)
on Edge 159.0.4402.55, PHP 8.3.35. Only the fixture was active. All three
pages use a site administrator with manage_options, a no-build core runtime
and a declared PHP floor of 8.0. PHP 8.0 itself was not tested. Delivery and
technical settings use separate sections of the existing option. Records
are read-only synthetic data. The hybrid handoff links to connection settings.

The 30 loads and 18 captures cover both hosts. Median time to control in
short, discovery and workspace order was 195/208/178 ms on 6.8 and
356/350/371 ms on 7.2. Search measured 8 and 9 ms. Both settings tasks
completed. The list returned correctly but had no failed-sync filter.
The roadmap suite passed 56 tests including negative authority, dates,
totals and predecessor cases. Scoped a legacy replacement to the WPS row.

## R17.2

2026-12-20 · Replaced the ambiguous pair of adjacent primary actions with
separately titled groups and adjacent scoped saves. Kept the same option and
server paths. Reviewed the Persian 320px rendering. The long title wraps above
its field. Both actions span their own group. White contrast against the
action/focus, muted, ink and error tokens is 6.84, 7.33, 15.89 and 7.65 to 1.
The local fallback works without admin theme helpers on 6.8 and coexists with
the 7.2 theme. No provider or new owner panel is necessary.

The [reference checks](../evals/wordpress-settings/r17_checks.cjs) passed on
both hosts at 1440 and 320px for keyboard submission, associated help and
errors, corrected input, rejection, delayed saves, retained edits, persistence
and profile isolation. The model and conflict harnesses also passed.

## R17.3

2026-12-20 · One authorized destination directory powers local search,
field-specific links and the two frequent commands. Register only inside the
advanced page when the host supplies the palette. Plain buttons with history
fit three topics. An optional native disclosure suffices for address guidance.
There is no long list or multiple-value setting.

The real 7.2 palette accepted callback via Ctrl+K and focused the endpoint.
On 6.8 the same address opens through search. Both hosts passed fragment,
Persian spelling, no-match, ambiguity, disabled recipient, guard, section-only
save, delayed invalid field, conflict and subscriber denial checks. Discovery
and validation unit scenarios passed. The setting does not imply a functioning
remote service.

## R17.4

2026-12-20 · Kept the no-build two-row page. Three additional failed-sync
records exercise pagination and sorting. The test data is bounded and local.
A limited list needs no DataViews bundle, record editor, bulk write or chart.
Retain existing dashboard decisions for independent products. The connection
link reuses native settings and cannot submit an operation.

Both 6.8 and 7.2 passed the failed filter and descending sort, cross-page
selection, second-page detail and Escape focus return, no records, no matches,
stale snapshot, simulated failure and recovery, authorization and subscriber
denial. No write request was emitted by list interaction. Product and resource
routing passed. These simulations do not demonstrate a real synchronization.

## R17.5

2026-12-20 · Persistent, section-named feedback distinguishes pending,
acknowledged, rejected and unknown saves. Text survives missing decorative
marks. No shared wp.icons global was present, so the no-build fixture uses
static marks and the existing CSS controls. No catalog, motion dependency
or new runtime panel. A short wait needs no skeleton. Optional help uses
native disclosure. Reset uses a named modal.

Four modes per host passed. The fixture injects resolved owner-off, user-off
and missing mark inputs before first paint. OS reduction was emulated.
Rapid toggle reversal, Escape, delayed focus stability, double activation,
retained late edits and acknowledged recovery after response loss passed.
Each pair of intended writes sent exactly two saves. The independent existing
icon-provider browser suite passed all 18 checks, including fallback. This
does not certify a third-party provider inside WordPress.

## R17.6

2026-12-20 · [Before](../evals/wordpress-settings/evidence/r17/before/report.json)
and [after](../evals/wordpress-settings/evidence/r17/after/report.json) have the
same producer, versions and cache policy. The final reference adds three failed
examples after the same first two records. No extra network requests, duplicate
React, chart or motion dependency. The command hook adds no registration
request. The common entry includes the hook, while only discovery registers it.
The 1,686 extra bytes cover layout, feedback and routing. Discovery adds 33 more
and the paged workspace adds 1,365. The measured totals include host resources.

| WP | Reference | Requests both | Script/style bytes before → after | Ready ms before → after | Search ms | Task ms and actions before → after |
| --- | --- | --- | --- | --- | --- | --- |
| 6.8 | Short | 41 | 585096 → 586782 | 195 → 158 | — | 362 (2) → 274 (2) |
| 6.8 | Advanced | 42 | 586528 → 588247 | 208 → 158 | 8 → 11 | 439 (6) → 368 (6) |
| 6.8 | Workspace | 41 | 588695 → 591746 | 178 → 132 | — | partial 271 (3) → 748 (6) |
| 7.2 | Short | 90 | 1640591 → 1642277 | 356 → 333 | — | 555 (2) → 391 (2) |
| 7.2 | Advanced | 91 | 1642023 → 1643742 | 350 → 286 | 9 → 10 | 533 (6) → 568 (6) |
| 7.2 | Workspace | 90 | 1644190 → 1647241 | 371 → 292 | — | partial 365 (3) → 744 (6) |

Loading and search are five-run medians per case. Task traces are single
English scripts in a Persian admin host. They changed a notification and
verified it on reload, changed a callback from one result while retaining
another edit, and inspected a record and returned. Both new workspace traces
also include a second round trip for failed synchronizations. The original
could not complete this part. The script took no wrong route and invoked no
help. It knows the controls. This measures executability, not human discovery
time. All budgets held, including the small rise in search latency.

The [supplemental Persian tasks](../evals/wordpress-settings/evidence/r17/persian-tasks.json)
ran on both hosts using the same final fixture. The [script](../evals/wordpress-settings/r17_tasks.cjs)
uses visible roles and task words without section names or field IDs. It
checks the sole enabled save, the result destination, draft retention,
persistence after reload and return to the filtered list with focus.
Each host took 2, 6 and 3 actions respectively. No wrong destination or
help opening was observed. This was scripted only. Edge had updated to
159.0.4402.72 for these tasks and the final discovery and validation reruns.
These times are excluded from the fixed before/after comparison.

| Persian reference | Baseline | Updated | Narrow | Browser 200% |
| --- | --- | --- | --- | --- |
| simple | [Wide](../evals/wordpress-settings/evidence/r17/before/current-simple-wide.png) | [Wide](../evals/wordpress-settings/evidence/r17/after/current-simple-wide.png) | [320](../evals/wordpress-settings/evidence/r17/after/current-simple-narrow.png) | [Focus](../evals/wordpress-settings/evidence/r17/native/current-simple-browser.png) |
| discovery | [Wide](../evals/wordpress-settings/evidence/r17/before/current-discovery-wide.png) | [Wide](../evals/wordpress-settings/evidence/r17/after/current-discovery-wide.png) | [320](../evals/wordpress-settings/evidence/r17/after/current-discovery-narrow.png) | [Focus](../evals/wordpress-settings/evidence/r17/native/current-discovery-browser.png) |
| workspace | [Wide](../evals/wordpress-settings/evidence/r17/before/current-workspace-wide.png) | [Wide](../evals/wordpress-settings/evidence/r17/after/current-workspace-wide.png) | [320](../evals/wordpress-settings/evidence/r17/after/current-workspace-narrow.png) | [Focus](../evals/wordpress-settings/evidence/r17/native/current-workspace-browser.png) |

The 36 comparison captures include 1440, 320 and CSS zoom stress. Both actual
Vazirmatn faces were measured on body and heading glyphs. Separate [native
zoom checks](../evals/wordpress-settings/evidence/r17/native/report.json)
verified 200% on all six combinations, unobscured target centers and no
document overflow. Corrected the captured viewport and spacing around the
workspace test controls and repeated the affected checks. External avatar
requests were blocked in the harness, so the host avatar can appear broken.
[Interaction evidence](../evals/wordpress-settings/evidence/r17/checks.json)
covers keyboard, access, recovery and motion. The synthetic [design contract](../evals/fixtures/wordpress-settings/DESIGN.md)
limits the host appearance to light. No dark, touch-device, screen-reader
or customer-approval claim.

## R17.7

2026-12-20 · Accepted the [portable candidate](../evals/r17-source.json)
at `1a809b3bb165c50e624efc65a44fb3a00dcde8489defdb50a5899f26192b5adc`.
Only three WordPress guides changed in the Skill. The synthetic plugin is
bound separately to the [rendered comparison](#r176).

### Decision review

Each [request](../evals/wordpress-settings/R17_CASES.json) went to a fresh
Codex context without conversation history. Each received the same extracted
92-file candidate, one request, a read-only boundary and a short answer format.
No reviewer findings, expected answers or other prompts were supplied.
Isolation was by context and resource instructions, without an OS file sandbox.
The lead reviewed [16 criteria across eight answers](../evals/wordpress-settings/r17-behavior.json).
The checks concern recommendations. They do not prove downstream implementation
or automatically grade future answers.

| Actual response | Accepted decision |
| --- | --- |
| [Short](../evals/wordpress-settings/r17-outputs/short.md) | Separate notification and title saves with public controls, retained drafts and a no-build host check. |
| [Advanced](../evals/wordpress-settings/r17-outputs/advanced.md) | Both phrasings reach the field or prerequisite. Safe links and search work without commands. |
| [Operations](../evals/wordpress-settings/r17-outputs/operations.md) | Native table, source-side filtering, stable context and focus on return. Richer views need a real benefit. |
| [Hybrid](../evals/wordpress-settings/r17-outputs/hybrid.md) | Shared visual roles. Separate configuration, retry authorization and service facts. |
| [Audit](../evals/wordpress-settings/r17-outputs/audit.md) | Prioritizes reported false success, retains PHP and checks the disabled field without editing. |
| [Older host](../evals/wordpress-settings/r17-outputs/older.md) | Check ComboboxControl on the host. Retain a labeled SelectControl fallback. No extra palette or theme requirement. |
| [Restricted](../evals/wordpress-settings/r17-outputs/restricted.md) | Server checks the recipient. Revoke stale results, counts, commands and sensitive drafts. |
| [Independent dashboard](../evals/wordpress-settings/r17-outputs/dashboard.md) | Compatible shadcn/ui, accessible chart values and primary corrections before dark approval and any authorized secondary language. |

### Evaluation limits and integration

An exploratory [local model](https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF)
run exposed a risk of combining unrelated saves and inventing shortcuts. We
clarified the [recommendation check](../skills/ui-ux-skill/references/products/wordpress-plugin.md#before-giving-a-recommendation)
and made the long-choice brief unambiguous. Early incomplete and truncated
generations were rejected. A separate [local diagnostic on the final candidate](../evals/wordpress-settings/r17-local-diagnostic.json)
still chose a common save, misread older-host availability and overrestricted
retained access. This limited-context run failed. It used selected excerpts
and structured fields. The eight independent full-package responses above
resolve the required cases for Codex. Do not claim general model conformance.

On the final source, [11 discovery](../evals/wordpress-settings/evidence/r17/discovery/r12-browser-results.json)
and [nine validation](../evals/wordpress-settings/evidence/r17/validation/r13-validation-results.json)
observations passed again. The same fixture passed [21 regression checks](../evals/wordpress-settings/evidence/r17/browser/browser-results.json).
The [two offline archives](../evals/wordpress-settings/evidence/r17/packages.json)
passed checksum, integrity, exact content and extracted resource routing.
Both exposed the same 92 Skill files. The plugin archive contains 99 files
in total. Evaluation material stays outside both.

The [evidence suite](../evals/wordpress-settings/test_r17_evidence.py) and
the local workflow checks passed. Four symlink tests skipped by Windows
error 1314 passed in an offline Linux container. Windows-specific path and
junction tests passed on Windows. These observations used the R17 candidate
with 3.7.2 metadata. The [release record](releases/3.8.0.md) covers the
subsequent version change and delivery checks.
