# WordPress Plugin Product Pack

Use only when the active product route includes `wordpress-plugin`.

This Product Pack applies to plugin-owned UI inside WordPress administration, including settings, configuration, onboarding, integrations, diagnostics, tools, status screens, maintenance, and plugin-specific operational workspaces.

Product design knowledge for WordPress plugins is maintained locally in this repository. Do not depend on an external design Skill for WordPress plugin UI.

## Shared-rule boundary

After this Product Pack is active, read `../shared-product-rules.md` and load only Shared Product UI Rules that are materially in scope.

Do not duplicate the cross-product contracts here. This Product Pack owns only its product/platform/host specialization and any local sub-routing described below.
## Required WordPress routing

Before major design decisions, classify the current plugin surface.

Record the actual administrator task, entry point and stable destination before
choosing navigation. For settings, include the visible name/intent aliases,
frequency/consequence, group, dependency, capability, default/effective value and
save scope. Keep operational tasks (review records, inspect a connection, recover
a job) separate from configuration; a hybrid can link them without mixing save
actions and operational commands. Reuse the existing product inventory instead
of inventing categories to fill a layout. Route only the affected portion below.

### Settings / configuration

Load:

`wordpress/settings.md`

Use for:

- settings architecture;
- admin forms;
- save/validation behavior;
- notices;
- advanced settings;
- import/export;
- license/account configuration;
- reset/default operations.

For new or explicitly authorized redesigned plugin-owned settings/configuration
surfaces inside `wp-admin`, stable public `@wordpress/components` controls are
required, including simple forms. The settings module routes its component guide
only for that surface. Audit-only work reports gaps; narrow fixes preserve their
requested boundary. Do not impose the mandate or guide on diagnostics, operations,
public themes/storefronts, block-editor extensions or other products merely because
they use WordPress. In hybrid plugins, apply it only to the settings portion.

### Onboarding / integrations

Load:

`wordpress/onboarding-integrations.md`

Use for:

- first-run setup;
- setup wizard;
- environment readiness;
- API credentials;
- OAuth/external authorization;
- connection testing;
- service/account connection;
- data sync onboarding.

### Operational collections and detail views

Apply this selection only to an actual operational list/filter/detail/edit task,
not to settings merely because this shared parent was read.

For data-heavy operational collections, evaluate public `DataViews` and `DataForm`
from `@wordpress/dataviews` against the actual list/filter/edit task and supported
host. They are conditional dataset tools, not the settings-form default. Verify
the package's WordPress entrypoint, dependencies and styles with the existing
build strategy; do not introduce REST, storage migration or a build pipeline just
to use them. A small native list/detail composition may be sufficient.


Preserve an adequate existing native list; an operational workspace does not
activate the settings-only component guide, a dashboard library default, Material
or motion. For hybrid pages, settings keep their own controls and save contract;
operational actions retain theirs. Audit-only work recommends without migration.

#### Operational reference

Put the record scope and freshness above filters. Show an identifiable row
with a readable status and named action. Return from details to the same
filter, sort order, page, selected IDs, scroll position and keyboard opener.
If the record disappeared, explain why and focus a surviving neighbor or
the list heading. Recheck access before revealing details or restoring state.
Distinguish empty source, empty filter, unavailable, stale and forbidden
results. Keep last confirmed status visible during recovery when authorized.

| Choice | Use when | Cost and fallback |
| --- | --- | --- |
| Existing native list or small semantic list | Few actions and a known bounded dataset | Reuse controls and markup. Scope pagination and selection explicitly. |
| [DataViews](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-dataviews/) | Genuine need for several view types, sortable columns, filtering and pagination | Verify the supported WordPress entrypoint, matching styles and dependency extraction on both hosts. Keep large queries at the source. Never present one page as a whole-dataset filter or bulk selection. Fall back to the existing list. |
| DataForm | Repeated structured record edits | Verify field keys, labels, dependencies, defaults, validation ownership and persistence. In settings, map each widget to the required public control and existing write contract. Reject if a backend change or lost field association would be necessary. |
| Trend or summary | Decisions actually depend on the comparison | Use a summary or table first. Load Chart.js on demand only for a useful trend without an existing solution. Retain accessible exact values, units, range and update time. |

Keep configuration, authorization, last successful check and job progression
as separate facts. Retry only a supported operation. A link to configuration
must preserve site scope and land on the relevant group. For an independently
scoped compatible dashboard, follow [the existing dashboard decision](../shadcn-ui.md)
including owner overrides. Do not apply it to the surrounding admin.

### Diagnostics / operations

Load:

`wordpress/diagnostics-operations.md`

Use for:

- Site Health;
- diagnostics;
- logs;
- support information;
- background jobs;
- scheduled work;
- maintenance/repair;
- destructive data cleanup.

### Multisite / Network Admin

Load:

`wordpress/multisite-admin.md`

Use whenever:

- WordPress Multisite is supported;
- Network Admin is involved;
- network defaults or per-site overrides exist;
- bulk operations affect multiple sites;
- network activation changes product behavior.

A task may load multiple local WordPress packs.

Do not load every WordPress pack for a narrow change.

## Host environment first

The plugin UI lives inside `wp-admin`.

Preserve the WordPress administration mental model unless the plugin provides a substantial application-like workflow with a clear product reason.

The plugin owns its surface, not the surrounding WordPress administration shell.

Do not redesign:

- the WordPress admin menu;
- global toolbar;
- unrelated admin pages;
- core notices from other products;

unless the scope explicitly requires integration behavior.

## Surface type

Classify the plugin UI as one of:

### Native settings extension

Use when the product mainly exposes configuration.

Prefer WordPress-native page structure, form patterns, notices, and familiar admin conventions.

### Plugin workspace

Use when users perform repeated operational work such as:

- reviewing records;
- managing queues;
- running workflows;
- monitoring integrations;
- editing domain-specific objects.

A stronger product/application UI may be justified, while still respecting the host environment.

### Hybrid

Use when a plugin has:

- WordPress-native settings;
- plus one or more application-like operational screens.

Do not force both surface types into one visual pattern.

Settings can remain native while the operational workspace uses a stronger product design system.

## Plugin-owned page patterns

### WordPress Admin Design System

Start with the task and its write boundary. Record the entry URL, role and
site/network scope, WordPress and PHP floor/current pair, available handles,
current layout and save or return path. Use real copy and the product's
approved foundations. Capture today's task, request count, transferred assets,
time to usable control and search latency before changing a busy page.
Agree budgets before comparing like-for-like runs. Use at least five runs
and report medians, cache conditions and any missing baseline capability.

| Decision | Route and outcome |
| --- | --- |
| One administrator changes notifications | Short settings. Show the consequence and a local save. Check the stored value after reload. |
| Several topics and alternate names for a callback | Advanced settings. Resolve aliases to one field or prerequisite. Save only its section. |
| Operator checks a failed synchronization | Operational workspace. Filter, inspect and return to the same record. Do not infer a dashboard. |
| Workspace also edits a connection | Hybrid. Follow the operational route for jobs and the settings route for configuration. Distinguish their permissions and actions. |
| Audit or small correction | Report gaps or fix the requested behavior within the existing stack. No automatic redesign. |
| Unsupported optional export | Keep the compatible public control or native list. If required settings controls cannot run on the support floor, flag the gap and resolve support before migration. Never silently raise the minimum. |

Choose the smallest pattern that supports the actual task; the following are
adaptable compositions, not mandatory pages or a new dashboard framework.

| Surface | Composition / behavior to preserve |
| --- | --- |
| Short settings | Visible heading, related fields/help and explicit save scope; no empty categories/search/sidebar |
| Multi-topic settings | Task-based sections and one local navigation; conditional search reveals the actual field while retaining drafts and hidden errors; use [settings discovery](wordpress/settings.md#settings-information-architecture) |
| Record workspace | Filter/search and visible result scope → useful row identity/status/action → detail/edit with a predictable return that retains filters/selection; distinguish no data from no matches and preserve selection semantics across pagination |
| Connection page | Separate configuration presence, authorization, last health check and synchronization; link to the relevant configuration destination, not a generic settings home; use [integration rules](wordpress/onboarding-integrations.md) |
| Background work | Show accepted/queued/running/failed/completed truthfully with actual scope and recovery; retry only when backend semantics support it; use [operations rules](wordpress/diagnostics-operations.md) |

Reuse approved typography, semantic colors, spacing and state conventions across
these surfaces without forcing identical layouts. Use native controls where they
fit; an operational page does not inherit the settings-only component mandate.
For a supported owner appearance policy, use its existing bounded tokens/controls;
do not build another theme engine or restyle WordPress chrome.

Review one realistic primary-language page in the real host before generalizing.
Use actual-length labels, empty/error/disabled/unsaved states and relevant overlays;
check narrow toolbar/menu/notices and focused controls. Keep evidence tied to the
source/handbook revision, language, viewport and state. Existing staged dark and
authorized-secondary review still applies; fixture engineering review is not
product-owner approval and does not mandate extra product variants.

## Before giving a recommendation

Keep the advice as small as the request. Check each relevant point against
the real product and the user's words.

- **Existing commitments.** Name each independent save and place its own
  public `@wordpress/components` Button next to its controls on a redesigned
  settings page. Preserve storage, validation, permissions and unsent edits.
  Never merge separate writes for visual simplicity. Acknowledge only what the
  server confirmed. For uncertainty, check the stored state before resubmission.
- **Discovery.** Find a setting with SearchControl. Choose one value from a
  long allowed list with a verified ComboboxControl or a labeled select fallback.
  These solve different problems. A disabled result should focus its reason.
  Reuse one permitted destination list for search, safe links and commands on
  a host that already offers a palette. Keep the host shortcut untouched.
- **Access changes.** A link locates a field. It grants no access and is not
  tied to the sender. Check the recipient's current capabilities on the server
  at entry, read, write and retry. Remove stale commands, results, counts and
  sensitive state on revocation. Keep only independently authorized work visible.
- **Operations.** Retain a suitable native list with source-side filtering and
  paging for large data. Return to the same selection, page and keyboard opener.
  Share visual tokens and feedback in a hybrid, never the settings submission
  and a job action. Keep public settings controls in configuration. Show job
  progress independently of stored credentials, authorization and service health.
- **Evidence.** Reported symptoms are reports. For an audit, rank only supported
  findings and propose checks before any changes. Leave unknown role mappings,
  shortcuts, limits and backend details unspecified. Do not claim tests ran.
- **Redesign.** Recommend compatible controls and a working fallback on the
  actual minimum host. Keep assets and tokens local. Review one responsive
  primary sample, correct it and obtain approval before required dark review.
  A secondary language needs a product reason and owner authorization after
  the theme decision. Record decisions in `DESIGN.md`.

## Menu placement and entry point

Choose menu placement based on product weight and frequency.

For a plugin with one ordinary settings/tools screen, prefer an appropriate existing WordPress menu rather than claiming a new top-level destination.

A dedicated top-level menu is more defensible when the plugin represents a substantial repeated-use product/workspace.

Before creating a top-level menu, ask:

- Is this a frequent destination?
- Does the plugin have multiple coherent subpages?
- Is it more than ordinary configuration?
- Would placing it under Settings or Tools make discovery materially worse?

Do not create a top-level menu for branding/status alone.

## Admin navigation

Read `../shared/navigation-wayfinding.md`.

WordPress specialization must preserve the relationship between:

- global `wp-admin` navigation;
- plugin entry point;
- plugin-local sections;
- tabs/subpages;
- application-like plugin workspace when justified.

Do not duplicate the same plugin destinations across equally prominent local navigation systems or visually detach a simple plugin page from the WordPress host.

## Capability boundaries

UI visibility and actions must follow actual WordPress capabilities.

Do not design against role names such as "Administrator" when the implementation uses capabilities.

Distinguish:

- can see page;
- can view status;
- can edit configuration;
- can perform operational action;
- can delete/reset data;
- can manage network-level configuration.

Do not:

- show enabled-looking actions that the current user cannot perform;
- rely on hiding a control as the security boundary;
- imply that UI permission changes backend authorization.

When implementation uses the standard Settings API submission path, account for the capability model imposed by WordPress rather than designing an impossible lower-privilege save flow.

## Capability-limited UX

For a user who may view but not modify:

- show useful read-only state when product requirements permit;
- explain that the setting is controlled by another authority;
- avoid presenting disabled controls without explanation;
- do not repeatedly invite an unavailable action.

For inaccessible content:

- prefer correct menu/page access control;
- use permission-denied messaging only when the user legitimately reaches the route.

## WordPress-native vs custom application UI

Reuse WordPress-native conventions when they fit the task.

A custom component system may be appropriate when the plugin provides a substantial product workspace, but visual difference must earn its complexity.

A custom interface must still respect:

- WordPress admin context;
- capabilities;
- localization;
- accessibility;
- notices/status integration;
- responsive admin behavior;
- safe navigation back to WordPress.

Do not build a visually disconnected mini-SaaS for a simple settings page.

Do not force an existing coherent product workspace back to default form-table styling merely for cosmetic consistency.

## Settings API awareness

When implementation uses the WordPress Settings API, design around its real contract:

- settings pages;
- sections;
- fields;
- explicit submission;
- validation/sanitization;
- error reporting;
- capability checks.

Use the local `wordpress/settings.md` pack for detailed UI rules.

The UI/UX Skill does not replace implementation security.

## Notices and messaging

### Interaction reference

| State | Visible communication and keyboard outcome |
| --- | --- |
| Waiting | Name the pending action and scope. Use status text with a labeled busy region, optional Spinner or a stable placeholder for a known layout. Guard repeat writes. |
| Acknowledged | Confirm only the submitted values. Retain later edits and unsaved markers. Never infer service health. |
| Rejected or uncertain | Keep a persistent Notice and correction link. Distinguish invalid or denied from a lost acknowledgement. Reconcile before resubmitting. |
| Disclosure or modal | Native details for optional context. Use Popover only when anchored help warrants it. Use Modal for consequential choices. Check the accessible name, expanded state, Escape, containment and return target. |

Use semantic icon roles from the product. Prefer an existing verified
`@wordpress/icons` export in a compatible build. Do not fetch an entire icon
set for a couple of states. A decorative mark can disappear without changing
the name or action. Preserve approved owner mappings and visible text.
Use [the motion and provider checks](../interactive-motion.md) for Aria Icons
or morphicons, licensing, failure fallback and the conditional Motion or
Animate UI paths. For a simple state change prefer scoped CSS. Apply the
strictest platform, owner and personal limit before painting, including
portals. Off eliminates transitions. No animation may own a write or completion.
Reverse quickly and repeat by keyboard with the provider missing. If close or
recovery finishes late, restore focus only when it is still owed. Never steal
focus from someone who already moved on.

Read `../shared/feedback-status.md`.

WordPress specialization:

- use WordPress admin notices only when the message belongs at admin-page/global scope;
- use page-local or inline feedback for field validation, connection tests, and local operations;
- do not use dismissible promotional nags across unrelated admin screens;
- dismissal must not imply the underlying problem is resolved.

## Onboarding and activation

Activation is not automatically onboarding.

If activation redirects or introduces setup, preserve WordPress expectations and avoid trapping users.

Use `wordpress/onboarding-integrations.md` when first-run/setup is material.

The first-run objective should be the first successful product outcome, not completion of every optional setting.

## Integrations

External service integration should model:

- configuration;
- authorization;
- connection state;
- service health;
- synchronization state;

as separate concerns.

Do not make a masked API key look equivalent to a healthy remote connection.

Use `wordpress/onboarding-integrations.md`.

## Diagnostics and Site Health

Prefer WordPress Site Health integration for environment/health checks that fit its model.

Use a plugin-local diagnostics workspace for domain-specific operational detail that would be noisy in Site Health.

Do not create a second fake "Site Health" page that duplicates WordPress core concepts.

Use `wordpress/diagnostics-operations.md`.

## Background work

Read `../shared/state-recovery.md` and `../shared/feedback-status.md`.

WordPress specialization must distinguish scheduled/backgrounded work from completed work for:

- imports/exports;
- sync;
- indexing;
- cache generation;
- migrations;
- cleanup;
- scheduled tasks.

Use `wordpress/diagnostics-operations.md` for detailed operational behavior.

## Dangerous and destructive actions

Read `../shared/destructive-high-impact-actions.md`.

WordPress specialization must distinguish:

- reset configuration;
- disconnect integration;
- delete cached/derived data;
- delete plugin-owned data;
- uninstall cleanup;
- rebuild/repair;
- migration;
- network-wide destructive action.

Do not collapse materially different WordPress data-lifecycle actions into one generic "Reset".

## Privacy and personal data

When the plugin collects, stores, exposes, logs, or sends personal data:

- make product-level privacy controls understandable;
- avoid collecting unnecessary data;
- avoid exposing personal data to roles/capabilities that should not see it;
- distinguish plugin settings from WordPress privacy/export/erasure tools;
- integrate with WordPress privacy tooling when implementation requires it;
- disclose external data transfer where relevant;
- avoid leaking personal data/secrets through logs and support exports.

Do not duplicate WordPress personal-data export/erasure UX merely to create a branded plugin flow when core tooling is the correct system surface.

Do not claim privacy-law compliance based on UI design.

## Data ownership and uninstall semantics

Clarify differences between:

- plugin configuration;
- cached/derived data;
- synchronized remote data;
- WordPress content;
- user/personal data;
- logs;
- generated files.

If the plugin offers "Delete data on uninstall", explain what data that means.

Do not let a broad checkbox conceal deletion of materially different data categories.

## Updates and migrations

When plugin updates require migrations or background upgrades:

- distinguish "plugin updated" from "data migration complete";
- show blocking vs non-blocking migration state;
- preserve usable areas when safe;
- explain when features are temporarily unavailable;
- provide repair/retry only when backend support exists.

Do not present an update-complete success state while required migration is still failing.

## Compatibility and dependencies

If the plugin depends on:

- another plugin;
- a theme capability;
- PHP/WordPress version;
- extension;
- remote service;
- REST access;
- cron/background processing;

communicate unmet requirements in actionable product language.

Avoid exposing raw version-comparison logic or internal dependency identifiers as the primary UX.

## Import / export

Import/export should specify scope and consequence.

Use `wordpress/settings.md` for configuration import/export.

Use `wordpress/diagnostics-operations.md` for long-running data import/export jobs.

Do not assume configuration export and operational data export are the same feature.

## Multisite / Network Admin

When Multisite is relevant, load `wordpress/multisite-admin.md`.

Never assume single-site "Administrator" semantics apply to Network Admin.

Make network-vs-site scope explicit.

## Responsive wp-admin

Read `../shared/responsive-adaptation.md`.

WordPress specialization must be validated inside the real `wp-admin` shell, including:

- expanded/collapsed admin navigation;
- toolbar;
- notices;
- plugin-local navigation;
- tables/forms;
- sticky/fixed controls;
- modal/dialog behavior.

Do not validate a plugin surface in isolation from its host.

## Accessibility

Read `../shared/accessibility-interaction.md` for the cross-product contract and `../accessibility.md` for QA/evidence.

WordPress specialization additionally verifies:

- native WordPress/HTML semantics when suitable;
- admin notice/status meaning;
- plugin-local navigation;
- settings/forms;
- diagnostics tables;
- responsive `wp-admin`;
- localization and RTL.

Do not claim accessibility compliance without evidence.

## Localization, Persian, and RTL

WordPress plugin UI must be localization-safe.

Design for:

- translatable strings;
- text expansion;
- plurals/counts;
- date/time/number localization;
- language-specific direction;
- mixed technical LTR content;
- translated notices/errors;
- longer button/menu labels.

For Persian-facing UI, the REQUIRED external `persian-writing` specialist owns Persian linguistic validation.

This Product Pack retains ownership of:

- WordPress admin structure;
- interaction;
- responsive behavior;
- RTL architecture;
- component layout;
- accessibility;
- mixed-direction UI handling.

Do not treat Persian admin UI as a mirrored English screenshot.

## Light/Dark appearance

Do not invent a plugin dark mode merely because the product supports custom styling.

Use Light/Dark behavior only when:

- the host/admin environment genuinely supports it;
- the plugin provides its own substantial workspace where theme control is product-owned;
- the user explicitly requested it.

Preserve contrast and status meaning across supported appearance modes.

## Plugin QA matrix

For significant WordPress plugin work, validate representative:

### Environment

- supported WordPress version/context;
- required dependency/service states;
- single-site;
- Multisite when supported;
- `wp-admin` shell.

### Permissions

- intended full-access capability;
- read-only/limited capability when product supports it;
- denied/inaccessible state;
- Network Admin/Super Admin when relevant.

### Settings

- defaults;
- edit/save;
- validation failure;
- advanced setting;
- reset;
- import/export when present.

### Onboarding/integration

- fresh install;
- prerequisite failure;
- invalid credentials;
- connect/disconnect;
- partial setup/resume;
- successful completion.

### Operations

- healthy status;
- warning/error;
- background job;
- stuck/failed job;
- retry/cancel when supported;
- destructive maintenance.

### Admin environment

- WordPress notices;
- plugin-local notices;
- narrow admin width;
- tables/forms;
- keyboard-only path;
- focus;
- zoom/text scaling;
- RTL/LTR;
- Persian linguistic QA when relevant.

### Data/privacy

- personal-data exposure boundaries;
- support/log export;
- uninstall/delete-data controls;
- multisite scope when relevant.

Do not claim plugin-wide validation for a local pack or environment state that was not exercised.

## Current canonical WordPress references

When WordPress behavior may have changed, prefer current WordPress Developer Resources.

Relevant canonical guidance includes:

- Plugin Handbook — Settings / Settings API
- Plugin Handbook — Administration Menus
- Plugin Handbook — Roles and Capabilities
- WordPress Site Health APIs
- WordPress admin notice hooks/guidance
- Plugin Handbook — Privacy
- Plugin Handbook — Internationalization
- Advanced Administration Handbook — Multisite / Network Admin

Official WordPress guidance refreshes implementation/context details; this local Product Pack remains the design authority.
