# WordPress Plugin Settings and Admin Forms

Use this local rule pack when the active product route includes `wordpress-plugin` and settings, configuration, admin forms, notices, import/export, license/account, or destructive configuration actions are materially in scope.

These are UI/UX rules. They do not replace WordPress security, sanitization, validation, nonce, or capability checks.

## Short settings reference

For a small form, put the heading and a one-line consequence above the inputs.
Use this reading order on both desktop and mobile.

| Region | Example and verification |
| --- | --- |
| Task | Report delivery → persistent toggle label → destination and retention help → Save delivery. Show an editable destination only when in scope. |
| Independent edit | Report title → text input → format hint or specific correction → Save report. Use a single save only when storage is actually atomic. |
| Status | Name what changed. Keep modified sections identifiable. Announce saving, confirmed, rejected or unknown outcomes. Retry with other edits intact. |

Map approved handbook values to local roles. A starting reference is a content
column up to 880px, 560px for fields, 24/19/16/14px for heading, group,
label/body and help. Use a 22px narrow heading, 1.6–1.8 line height, 8px
label gap, 16px between controls and 24px between groups. Reduce padding to
16px at narrow widths. Start-align text, keep labels above text inputs,
allow long translations to wrap, isolate technical values and put the primary
action directly below its group. Use a quiet one-pixel border or whitespace
for separation. Do not put unrelated commits in one action row.

Bind semantic ink, surface, separator, action, error and focus colors to
approved values on the owned root. Scope portal styles separately. When
a supported provider adds value, mount it locally with verified admin colors
and test the same task without it. Preserve forced colors, keyboard focus and
host styles. Only existing appearance permissions can override allowed roles.
Test long labels, described errors, busy and failure, correct and reload, then
compare the neighboring admin page. Record verified tokens in `DESIGN.md`.

## Settings component activation

For new design or an explicitly authorized redesign of a plugin-owned settings
surface inside `wp-admin`, use stable public `@wordpress/components` for standard
inputs, actions, feedback and applicable interactive panels. A small form is not
an exemption; importing one library button while recreating its standard controls
does not satisfy the requirement.

Read [the local component guide](components.md) when selecting, designing,
implementing or reviewing those settings controls. Both the `wordpress-plugin`
route and the owned settings surface are required. Loading this module for notices
or a non-settings admin form does not activate that guide or mandate by itself.

Audit-only work identifies the gap without migration. A narrow repair, such as a
clipped label, does not authorize a page rewrite. A demonstrated compatibility gap
needs evidence and a bounded resolution proposal; do not silently choose a different
library or change storage/permissions. Semantic HTML is still appropriate for
headings/layout, or a genuine stable-component gap with a recorded reason.

## WordPress-native settings model

Prefer WordPress-native settings conventions when the job is ordinary configuration.

When implementation uses the WordPress Settings API, preserve the mental model of:

- settings page;
- sections;
- fields;
- explicit save;
- validation/error feedback;
- capability-gated submission.

Do not invent an application-like settings shell merely because custom components are available.

A custom application-like UI is justified only when configuration itself is a substantial workflow that benefits from richer interaction.

## Settings information architecture

### Direct destinations

Show one labeled SearchControl, result labels with their task context and
one navigation layer above the active group. Three peer topics can use
ordinary current-page buttons with real history. Evaluate Navigator for
true drill-down, tabs for peers only with the full keyboard pattern, a
ComboboxControl for long choices or FormTokenField for several allowed values.
Do not let free tokens introduce unknown IDs. Use native details for optional
instructions, outside the path to prerequisites and errors.

Build a single permitted directory from the server-authorized screen. Each
entry has a stable public destination, group, label, safe help and aliases.
Resolve the same entry for a local result, direct fragment and optional
command. Check authorization at entry and again on read/write. Reject unknown
or removed destinations without hints, counts or draft data. Never reflect a
query or user value into a URL. An example maps callback and webhook to
the connection address. A disabled recipient leads to delivery instructions.

Exercise loss of access during a save and during outcome recovery. Distinguish
confirmed capability loss from an expired nonce or transport failure. On
revocation unmount affected controls and commands, clear restricted drafts,
pending snapshots and results, block stale callbacks and announce a safe
destination. Keep separately authorized work. Require renewed authorization
before restoring any removed surface.

If a host command palette is already active, register a small number of
frequent destinations on the relevant page with public `useCommand` and
stable namespaced IDs. Close the palette first, then move focus after its
return handler. Clean up when eligibility changes. Keep shortcuts owned by
WordPress. Test loss of palette, back/forward, direct opens and denied roles.
For cross-page jumps, guard pending work before leaving. A hidden validation
error must remain reachable without discarding other drafts.

Group settings by user intent, consequence, and frequency.

Inventory actual options, their dependencies, effective/default values, capability
and consequences first. The examples below are possible groups, not a required
category list. Do not create empty categories or include diagnostics merely to
fill a settings tab. Use sections for a short form; use tabs only for independent
topics and disclosure for genuinely secondary options. Keep critical prerequisites
and errors findable when their field is in another tab or collapsed section.

Settings search is justified by actual volume/findability, not by convention.

When discovery is difficult, index only authorized setting names, help and curated
user-intent aliases, grouped by their user-facing destination. Include common
phrasing (for example webhook → connection endpoint); do not expose option keys,
secrets, entered values or metadata hidden by capabilities. Apply permission
filtering before matching/counting, and enforce the same capability on the server.
Normalize appropriate locale differences for matching only: Persian ی/ي, ک/ك,
diacritics and spaces/half-spaces; keep the displayed label/value unchanged.
Build the index from the same localized labels used by the controls, including
the full label when the result uses a shorter name. Match multiple words within
one permitted destination and test actual task phrases such as “where reports
get sent back”. In each supported language, search every displayed destination
label and verify the resulting field or prerequisite. Also test terms spanning
different destinations, ambiguous matches and permission changes.

A result must open the actual group/disclosure and identify the destination field,
not merely show a matching snippet. Move keyboard focus to that field; when it is
disabled or inherited, focus its explanation/prerequisite without enabling it.
Support result selection, dismissal and focus return; an ordinary labelled search
plus a list of links/buttons is preferable to an incomplete combobox. Announce
result counts/no results without moving focus on each keystroke. Clearing search
restores useful navigation. Never silently select an ambiguous result.

Section changes, search and back navigation must preserve unsaved edits and ongoing
save/recovery state. Keep draft ownership above the changing panel; use only stable
non-sensitive destination identifiers in URLs, not values or credentials. Do not
add browser storage for draft persistence without its own approved privacy contract.
Show a persistent, linked summary for late validation errors in hidden groups.
Focus the invalid control automatically only if the user is still waiting at
the original submission. Once they move on, preserve focus, active group, query,
history and newer edits. On explicit error selection reveal the control or
its prerequisite and move focus there. Keep save scope, unsaved status,
uncertain outcomes and conflict recovery visible across navigation.

Test actual tasks with raw wording rather than telling reviewers the destination.
Record success, wrong turns and help needed; compare measured time/steps with a
retained baseline only when claiming improvement. Agent discovery is not human
usability certification. Reorganize repeated wrong destinations before adding more
navigation layers. Short forms should remain straightforward without search.

Common groups may include:

- General
- Integrations
- Notifications
- Content/behavior
- Display/appearance
- Advanced
- Import/export
- Privacy/data
- Diagnostics
- License/account

Do not mirror:

- PHP class names;
- REST route groups;
- database tables;
- option keys;
- internal module folders.

Avoid tab-within-tab structures.

If a settings page needs many levels, reconsider the information architecture before adding another tab row.

## Visual acceptance criteria

Inspect the approved `DESIGN.md` or observed existing baseline. Record content/field
widths, heading levels, spacing, label/help/error placement and save-action location
for the actual short/multi-topic layout before rendering. Reuse settled palette,
fonts and scales; propose missing choices without claiming owner approval. Do not
derive a universal page template from the component library.

Validate inside the host at normal and narrow widths: labels/help wrap without
clipping, controls fit, section priority remains clear, the save action remains
discoverable and its scope is explicit. Inspect overlays outside the app root too.
Component-library use does not establish visual approval. Do not invent a plugin
dark mode or appearance panel for this settings task.

For design or redesign advice include the next review decision for this product,
even on a short form or a settings region within a hybrid. Follow the
[sample approval sequence](../../design-foundation-workflow.md#phase-1--one-primary-design-feedback-approval).
Correct and approve one responsive primary revision. Then review required dark
separately, reuse an approved primary dark treatment, or document the evidence
for a light-only scope. Start a needed secondary layout only after that decision
and owner authorization for the named surface. Reuse an existing authorization
within scope. Record revisions, decisions and pending reviews in `DESIGN.md`.
Visual acceptance and rollout permission are separate.

## Defaults and inherited values

Users should understand whether a value is:

- default;
- explicitly configured;
- inherited;
- overridden;
- unavailable due to capability/environment;
- controlled at network level.

When safe, show the effective value as well as the override source.

Do not make users infer whether clearing a field means empty, default, inherited, or disabled.

## Save model

Choose and communicate one save model:

- explicit Save Changes;
- per-section save;
- immediate update;
- staged Draft -> Apply;
- network/default + site override.

Do not mix immediate and explicit-save settings without clear distinction.

When explicit saving is used:

- show unsaved state when material;
- preserve valid input after validation failure;
- explain partial failure;
- do not show success before authoritative save;
- return focus/attention to the relevant error where practical.

Distinguish initial/loading, edited, saving, confirmed saved, rejected and unknown
outcomes. An initial-load error must not expose default-looking values as stored
state or enable a destructive save; provide a recoverable load action.

Capture the submitted revision and disable unintended duplicate requests. If the
user edits while saving, apply a returned acknowledgement only to its submitted
snapshot; retain newer edits and the unsaved indicator. Guard meaningful unsaved
navigation according to the actual product save model.

Track the keys actually sent separately from the form snapshot. If a previously
omitted field becomes active before acknowledgement or recovery, preserve its
unsent value. Test both direct and lost replies, a still-disabled field and an
explicit reset. A reset owns its named scope only.

Keep pending, failed and modified sections identifiable across navigation.
Name each affected section in persistent feedback and associate its status with
its navigation item. Saving a different group cannot dismiss a transport failure
or clear an outstanding correction. Reconcile uncertainty before accepting retries.

For per-section saving, merge/submit according to the existing storage contract:
omitted fields must not erase other sections, and other unsaved section drafts
remain intact. Do not switch existing Settings API/REST/option keys automatically.

A lost response can follow a committed write. Show an unknown outcome, preserve
safe edits and reconcile authoritative state before claiming success or repeating
a potentially non-idempotent operation. A confirmed rejection and an uncertain
commit are different recovery paths.

When multiple administrators can edit simultaneously, inspect and exercise the
existing conflict contract. Detect/recover stale edits where the backend supports
it; do not promise protection it lacks. Retain the user's intended values while
showing newer stored values and a deliberate reconciliation path. A required new
versioning/storage contract needs separate authority, not an automatic UI-driven
backend rewrite. Record product evidence if concurrent editing is not applicable.

## Validation and errors

Validation messages should explain:

- what is invalid;
- where the problem is;
- what format/range is expected;
- whether the previous saved value is still active.

For multiple errors:

- keep field-level messages;
- provide a useful summary when the page is long or complex;
- preserve user input where safe.

Do not rely on color alone.

Use the shared [forms](../../shared/forms-data-entry.md),
[state/recovery](../../shared/state-recovery.md) and
[feedback](../../shared/feedback-status.md) contracts rather than duplicating their
general method. WordPress specialization owns submission, host notices, section
scope and configuration semantics. A transient toast cannot be the only record of
a save failure or uncertain outcome.

## Admin notices

Use WordPress notices for information that belongs in the admin notice model.

Choose severity according to consequence:

- success
- info
- warning
- error

A dismissible notice should not imply that the underlying problem is resolved.

If a notice must remain dismissed across pages/sessions, persistence must be implemented intentionally; the standard dismiss affordance alone is not a durable preference.

Avoid:

- global notices for page-local low-risk information;
- promotional nags on unrelated admin pages;
- repeated notices that cannot be acted on;
- using update-style nags for ordinary plugin messaging.

## Page-local feedback

Prefer inline/page-local feedback when the message applies only to:

- one field;
- one section;
- one connection test;
- one import/export operation;
- one local action.

Do not send every successful toggle or test result to a global admin notice.

## Advanced settings

Advanced settings should be:

- clearly separated;
- explained in terms of consequence;
- safe by default;
- discoverable to expert users without intimidating ordinary users.

Do not use "Advanced" as a dumping ground for poorly organized settings.

For dangerous expert controls, include:

- consequence;
- scope;
- recovery;
- reset/default path where available.

## Import / export

For import/export configuration:

Define:

- what is included;
- what is excluded;
- format/version;
- whether secrets are included;
- whether existing values are overwritten or merged;
- validation before apply;
- preview/diff when consequence is high;
- rollback/recovery when feasible.

Do not export secrets by default unless the user explicitly needs that and the security model allows it.

For import:

- validate before applying;
- report invalid/unknown fields;
- avoid partial silent application;
- distinguish compatibility warning from fatal error.

## Reset and defaults

Separate these concepts:

- Reset this field
- Reset this section
- Restore plugin defaults
- Remove plugin data
- Uninstall cleanup

Do not label all destructive configuration actions "Reset".

For broad reset actions:

- explain scope;
- identify irreversible consequences;
- require deliberate confirmation proportional to risk;
- offer export/backup first when useful.

## License and account surfaces

Treat license/account management as an account/integration surface, not a normal text setting.

Where relevant, show:

- current state;
- account/license identity;
- activation scope;
- expiry/renewal status;
- update entitlement if applicable;
- connect/reconnect/deactivate actions;
- errors and recovery.

Do not expose full secrets unnecessarily.

Do not imply that a successful UI action changed licensing state until authoritative confirmation is received.

## Sensitive values

For API keys, tokens, passwords, or secrets:

- distinguish stored from not configured;
- avoid revealing the full saved secret by default;
- allow replacement without forcing reveal;
- communicate whether clearing removes the credential;
- separate secret storage state from connection health.

Do not use a masked string such as `••••••` as evidence that a remote connection is working.

## Accessibility

Settings/forms should support:

- persistent labels;
- field descriptions associated with controls;
- keyboard navigation;
- visible focus;
- meaningful error association;
- no placeholder-only labeling;
- sufficient target size;
- text zoom/reflow;
- semantic grouping.

Use the required stable library controls and their semantic/keyboard behavior for
in-scope new/redesigned settings. Native HTML remains appropriate for structure
and recorded stable-component gaps; it is not a simplicity waiver.

## Responsive wp-admin

Test the page inside the real WordPress admin shell.

Resolve:

- narrow admin menu state;
- wrapping labels/descriptions;
- table overflow;
- button grouping;
- side-by-side fields;
- sticky bars;
- tab navigation;
- notices.

Do not validate a settings panel in isolation from `wp-admin`.

## Validation checklist

When this pack is active, test representative:

- first load with defaults;
- modified but unsaved state;
- successful save;
- validation failure;
- permission-limited state;
- advanced setting;
- sensitive credential state;
- import validation;
- reset/destructive confirmation;
- admin notice behavior;
- narrow `wp-admin`;
- RTL/LTR when supported.

Also exercise first-load failure, duplicate submission, edits during saving,
per-section value preservation, response loss after a committed write, applicable
concurrent editing and hidden-group error discovery. Denied/reset/secret paths
must verify retained data as well as the visible message. Match validation to
features actually present; do not invent import, secret or Multisite workflows.
