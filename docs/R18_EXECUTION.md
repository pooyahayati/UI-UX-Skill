# R18 audit corrections

## Authority

On 2026-12-20 the owner requested correction of all eight findings from
the 3.8.0 audit. This authorizes local implementation, guidance and tests.
Keep existing storage, WordPress permissions, supported hosts and design
approval order. The examples use synthetic data. The subsequent
[3.8.1 delivery decision](releases/3.8.1.md#authority) supersedes the local
limit for merging, publishing and updating this Skill locally.

The [roadmap](../ROADMAP.md#r18-audit-remediation) tracks progress. Preserve
the original R17 observations as historical evidence. Check new behavior
against the changed inputs independently.

## R18.1

Findings 1 and 5 concerned lost recipient edits and misleading save status.
The [settings specimen](../evals/fixtures/wordpress-settings/plugin/app.js)
records the submitted keys separately from the form snapshot. An address
omitted during a disabled save survives reactivation, including a lost reply.
An inactive field that stays inactive returns to its stored value. A confirmed
reset owns only its section. A failed section keeps its own notice and named
unsaved status while other sections save. Unknown outcomes still block replay.

The [handler tests](../evals/wordpress-settings/test_r18.cjs) exercise direct
and recovered replies, reset, independent rejection and later successful retry.
The [browser run](../evals/wordpress-settings/evidence/r18/browser.json) also
checks the recipient after another save and a full page load.

## R18.2

Finding 2 concerned stale settings after confirmed access loss. A denied initial
read, save or outcome check clears the protected state, pending data, search
and commands. Further writes require a fresh authorized page. An expired nonce
retains the independent validation state. All sections in this specimen share
one capability.

On each disposable WordPress host, a second administrator entered a synthetic
replacement and lost access before submitting it. The server returned a denial,
the revision stayed unchanged and focus moved to the denial. The 7.2 check
also queried the native command palette after revocation. The runner restores
the test role on exit.

## R18.3

Finding 3 concerned late errors interrupting the administrator. The submitted
field gets automatic focus only while the user is still waiting. Otherwise
the current section, typed query and navigation history stay in place. The
user can select a persistent error link to reveal and focus the field, including
inside a collapsed panel. Newer corrected values reject stale errors.

The [nine validation cases](../evals/wordpress-settings/evidence/r18/validation/r13-validation-results.json)
and [compatibility run](../evals/wordpress-settings/evidence/r18/regression/browser-results.json)
cover immediate feedback, delayed replies, explicit keyboard navigation, and
other sections saving independently. The latter covers 21 observations on
WordPress 6.8 and 7.1.3. An initial run found the modal frame inherited the
host language direction when portaled outside the form. Scoped dialog rules
now follow the form. Retests include both language directions and preserve
left-to-right technical input.

## R18.4

Finding 4 concerned discovery by the displayed field name. The controls and
directory share the full localized labels. Search filters capabilities first,
then compares exact labels, terms and same-destination words. The callback
destination understands “where reports get sent back”. Values and secrets stay
outside the index.

The [discovery run](../evals/wordpress-settings/evidence/r18/discovery/r12-browser-results.json)
covers 11 observations. The separate browser run reads five visible labels in
each language from the rendered controls, verifies each destination or disabled
prerequisite, and checks its fragment. The [interaction matrix](../evals/wordpress-settings/evidence/r18/checks.json)
and [native zoom captures](../evals/wordpress-settings/evidence/r18/native/report.json)
cover three patterns on WordPress 6.8 and 7.2. The six 200% views had no
horizontal overflow or obscured focus target.

## R18.5

Findings 6 and 7 concerned review order and unsupported theme claims. Four
[predeclared briefs](../evals/wordpress-settings/R18_CASES.json) cover short,
advanced, hybrid and older-host settings. Each evaluator received a single
brief and the extracted Skill in a fresh context. All 16 criteria passed
[review](../evals/wordpress-settings/r18-behavior.json). The review distinguishes
primary corrections, applicable dark approval, authorized localization and
separate rollout permission. Tests reject missing and substituted criteria,
failed outcomes, altered answers and mismatched source records.

The [Material validator](../scripts/validate_material_sample.py) rejects a
translation using an unapproved theme even when its markup agrees with the
metadata. Excluded and proposed translations cannot carry approval. The
[15 tests](../scripts/test_material_sample.py) cover light-only, dark-primary
and separately approved dark workflows.

## R18.6

Finding 8 concerned a stale public preview after two owners changed appearance.
After a successful conditional save, the reader and the editor use the same
rendering function for the verified public snapshot. The private preview has
its own verification. A failed save cannot advance the displayed base.

Before correction the [handler](../scripts/test_runtime_recovery.mjs) and
[browser](../scripts/test_runtime_recovery_browser.mjs) tests both reproduced
version 1 beside a draft based on version 2. All 13 handler scenarios and the
two-owner browser run now pass. The latter checks the root and public preview
against server values for color, spacing and type size, with a different
private palette. Publication stays disabled during preview verification.

## Scope of verification

These are synthetic local evaluations of the [recorded inputs](../evals/r18-source.json).
The portable change is confined to the [WordPress settings guide](../skills/ui-ux-skill/references/products/wordpress/settings.md).
The [candidate packages](../evals/wordpress-settings/evidence/r18/packages.json)
retain 3.8.0 metadata. The archive checks cover 92 standalone and 99 plugin
members. Historical R17 prompts use the original settings guide snapshot.
The current tests require the full changed source and verify the predecessor
before comparing historical evidence. No customer site, human usability study,
deployment or publication is covered here. The separate [3.8.1 delivery
record](releases/3.8.1.md#publication) verifies the published packages and
managed installation.
