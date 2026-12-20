# R17 WordPress Admin Design System

## Authority

On 2026-12-20 the owner requested an ordered roadmap with acceptance criteria
for a WordPress Admin Design System. This decision covers these two planning
documents only. Implementation, changes to tests or dependencies, new
installations, commits, publication and deployment remain outside this decision.
The [later execution instruction](R17_EXECUTION.md#authority) supersedes the
planning-only restriction for local implementation and tests.
The [3.8.0 delivery decision](releases/3.8.0.md#authority) covers the merge,
publication and managed local update for R17.

[ROADMAP.md](../ROADMAP.md#r17-wordpress-admin-design-system) owns all status
and prerequisites. After an implementation instruction, link that decision from
the ledger and work in order. Record the revision, checks, results, remaining
limits and dated acceptance for each stage. Update the count and active/next
rows together. A required check that could not run stays open.

## What changes for an administrator

| Pattern | Representative task | Design outcome |
| --- | --- | --- |
| Short settings | Change a notification preference and confirm it persisted | The setting, its consequence and its save action are visible together. |
| Advanced settings | Find a callback address using the words “webhook” or “callback”, resolve a dependency and save only that section | Search opens the correct field or explains what prevents editing. Changes in other sections survive. |
| Operational workspace | Filter failed synchronizations, inspect one record and return | The operator keeps the filter, page, selection and keyboard position. Status reflects the last confirmed operation. |

The goal is a recognizable visual family with layouts suited to each task.
Keep the [WordPress product route](../skills/ui-ux-skill/references/products/wordpress-plugin.md).
Extend its existing modules and reuse the [synthetic plugin](../evals/fixtures/wordpress-settings/README.md).
Keep product decisions in the product's `DESIGN.md`. Reference examples and
browser evidence belong in the repository's evaluation area. The installed Skill
must carry the design guidance needed to use each pattern without access to
that area. Each pattern should explain when to choose it, show its layout and
states, identify the simplest compatible controls and describe how to verify it.

## Baseline and boundaries

The planning baseline is [3.7.2](releases/3.7.2.md) at
[main 6bdf174](https://github.com/pooyahayati/UI-UX-Skill/commit/6bdf1749af1a223f7b8cca6b97b266fd3f33bdba).
[R12](R12_WORDPRESS_ADMIN_DESIGN.md) already covers task grouping, Persian
search, drafts and sample pages. [R13](R13_EXECUTION.md) protects error ownership,
surface routing and review order. [R16](R16_EXECUTION.md) verifies active-field
saves, rendered fonts and recovery. Preserve those results and test changed
behavior against fresh evidence.

- Scope covers plugin-owned pages in `wp-admin`. Keep core navigation, unrelated
  screens, public pages, the editor, other product routes and existing permissions
  intact. Do not introduce a new Product Type, mandatory framework, specialist
  or general settings engine.
- Preserve option keys, defaults, storage formats, Settings API and REST
  contracts, capabilities, nonces, secret handling and site/network scope.
  An audit or small fix stays within its requested boundary.
- Follow the established sample sequence. Show one responsive primary proposal
  using the product's language, direction, real copy, fonts and approved tokens.
  Resolve feedback and approval before any required dark treatment. Keep the
  documented primary-dark and evidenced light-only paths. A secondary layout
  needs a product need and owner authorization. Synthetic review never grants
  product approval.

## R17.1

**Choose the page pattern and establish the comparison.** Start here because a
short form, a multi-topic configuration and a records workspace have different
interaction and loading costs.

1. Map each example to its user, task, permission, existing stack, save scope,
   minimum supported WordPress/PHP host and current supported host. Classify
   hybrid pages per region. A short form gets no empty sidebar or search. A
   records table alone cannot activate dashboard defaults.
2. Extend the [component guide](../skills/ui-ux-skill/references/products/wordpress/components.md)
   with a decision table for public exports, required assets, checked versions,
   fallback and reason to load each optional package. Retain the stable public
   `@wordpress/components` requirement for controls on new or explicitly
   redesigned settings. Preserve existing no-build paths. A missing optional
   package must leave a usable native route.
3. Before changing specimens, capture the same tasks, screenshots, network
   requests, asset bytes, time to usable controls and search response on both
   hosts. Record environment, run count, cache, dataset, tolerances and the
   intended improvement per pattern. Keep the comparison method fixed through
   R17.6.
4. During implementation, register this seven-row ledger in
   [roadmap policy](../scripts/roadmap_policy.py) with [regressions](../scripts/test_roadmap_policy.py).
   Verify rejection of skipped prerequisites, contradictory totals, unauthorized
   starts and completion without dated evidence. Preserve prior ledger checks.

**Exit evidence** — A routing matrix for all three examples plus hybrid,
narrow-fix and unsupported-host cases, baseline measurements and ledger checks.

## R17.2

**Define the visual system on the smallest useful screen.**

1. Specify content width, heading and label hierarchy, type scale, spacing,
   alignment, borders, density, helper/error placement and save position.
   Demonstrate these on the short form with realistic long labels and an error.
   Reuse the same label, help, status and action conventions in R17.3 and R17.4.
   Use headings for ordinary groups and `Card`, `CardHeader` and `CardBody`
   only when grouping clarifies a task.
2. Show how approved values map to plugin-scoped CSS and supported semantic
   tokens. Evaluate `@wordpress/theme` and a locally scoped `ThemeProvider`
   with optional `getAdminThemeColors()` from `@wordpress/admin-ui`. Check
   exports against the target runtime. Verify a local style fallback without
   those packages and unchanged styles on a neighboring admin screen.
3. Use a labeled native input or toggle, explicit action and persistent feedback.
   Show default, modified, invalid, saving, saved and failed states. Confirm
   keyboard access, visible focus, contrast and the stored value after reload.
   Existing appearance controls may adjust allowed tokens within the plugin.
   Never add a new appearance panel solely for this work.

**Exit evidence** — A reviewed short-form reference, token mapping and host
comparison. Identify the primary action and its scope at both widths. Verify
that labels, help and errors stay associated with their controls after wrapping.
An administrator can correct an invalid entry and recover after failure without
losing another edit.

## R17.3

**Make advanced settings directly reachable.**

1. Organize by user intent with one navigation layer. Evaluate `Navigator` or
   tabs for distinct topics, `ComboboxControl` for long choices and
   `FormTokenField` for multiple permitted values. Test accessible disclosures
   for secondary options. Treat `@wordpress/ui` candidates such as `Tabs` and
   `CollapsibleCard` as conditional on public status, host support, style
   isolation and a working fallback.
2. Keep [settings search](../skills/ui-ux-skill/references/products/wordpress/settings.md)
   visible when justified. Add a direct destination for each approved alias.
   Where supported, expose frequent destinations through `@wordpress/commands`
   in the existing command palette. Do not intercept its shortcut. Load only
   the small authorized command registration where needed. Keep local search
   and links usable without the palette. Reuse the same permission-filtered
   destination map for local `SearchControl` results and registered commands.
3. Verify synonyms, Persian character variants, no matches and ambiguous terms.
   Reuse the [Persian webhook task](../evals/wordpress-settings/R12_TASK.md)
   as a regression case and reserve unseen wording for fresh evaluation.
   A result reveals the field, or focuses the prerequisite when disabled.
   Hidden options, counts, entered values and secrets must not leak via search,
   commands or URLs. A deep link checks permissions again. Preserve drafts on
   navigation, including an explicit guard before leaving unsaved changes.
4. Show which section will save. Simulate delayed validation, a hidden invalid
   field, a failed request and a conflicting save. Restore the correct field
   and preserve unrelated edits, inactive values and untouched credentials.

**Exit evidence** — A multi-topic example with a task trace from both local
search and a supported command, a palette-unavailable fallback and a restricted
role. Each valid route ends at the intended control or its explanation. No
unrelated value changes on save.

## R17.4

**Build the operational pattern around a complete task.**

1. Compare a native list with `DataViews` from `@wordpress/dataviews` for
   searchable collections, sorting, filters, pagination and permitted bulk
   actions. Use the supported WordPress entrypoint for the build. Keep large
   datasets paged at the source. Never imply that a page-local filter or
   selection covers all records.
2. Evaluate `DataForm` for structured record editing or complex, repeated
   settings groups. Require an explicit mapping to the existing settings
   controls, validation and save contract wherever settings are involved.
   Reject a composition that needs a new backend, loses field associations
   or cannot preserve defaults and error ownership.
3. Exercise list → detail → return with stable row identity. Cover no data,
   no matches, permission denial, stale data and recoverable errors. Show
   connection configuration, authorization, last successful check and job
   progress independently. Retry only when the operation supports it.
4. For a genuine compatible dashboard, preserve the existing
   [shadcn/ui decision](../skills/ui-ux-skill/references/shadcn-ui.md) and
   explicit owner choices. Use a summary or table for simple metrics. Consider
   `Chart.js` only for a useful trend without an existing chart solution.
   Load charts on demand and expose exact values, units, range and freshness
   without relying on color or a canvas.

**Exit evidence** — A workspace reference shows the round trip, retained
selection and recovery. A comparison explains each chosen library, its cost
and its fallback. A hybrid specimen keeps the native settings contract.

## R17.5

**Make feedback understandable with or without animation.**

1. Map interaction states to text, icons and focus. Use `Notice` for persistent
   failures, a labeled busy indicator for waits, a skeleton only where useful,
   `Popover` for optional help and `Modal` for consequential confirmation.
   Pending, acknowledged, failed and uncertain saves remain distinct.
2. Evaluate selected `@wordpress/icons` exports first for native actions.
   Preserve existing semantic icon roles, owner overrides and static fallbacks.
   Consider Aria Icons or morphicons for a meaningful state change, subject to
   the existing license and provider checks. Never load a full icon catalog
   for a handful of actions.
3. Follow the [motion policy](../skills/ui-ux-skill/references/interactive-motion.md).
   Prefer CSS for simple transitions. Consider Motion or Animate UI only for a
   justified interaction in a compatible stack. Test reduced motion, owner and
   user opt-out, provider failure, rapid reversal and keyboard-only operation.

**Exit evidence** — The same actions complete with motion disabled and with
a missing provider. No duplicate writes or misleading success. Accessible
names, expanded state, error visibility and return focus remain correct,
including delayed close and a user moving focus during recovery.

## R17.6

**Verify rendered quality, findability and speed.**

Run all three references in isolated real WordPress admin hosts using the
R17.1 comparison. Reuse the [WordPress evaluation harness](../evals/wordpress-settings/README.md).
Keep the approved product scope separate from the Skill's synthetic capability
tests. Retain the previous compatibility floor unless a documented product
decision changes it.

| Check | Acceptance |
| --- | --- |
| Visual and responsive | Review before/after captures at normal and narrow widths, including 320 CSS px, and at 200% zoom. Labels, help, status, focus and save actions remain readable and reachable. No page-wide horizontal scroll or overlay obscuring the active field. Contain necessary table scrolling. |
| Language and accessibility | Exercise Persian RTL and an LTR control in the test fixtures. Verify the actual rendered regular/bold faces, default Vazirmatn for Persian unless overridden, mixed identifiers, keyboard order, overlays and contrast. Test applicable dark states and reduced motion. |
| Task completion | Run the three plain-language tasks without revealing section names. Record success, elapsed time, actions, wrong destinations and help. Each task completes unaided with no lost edits. Advanced search reaches the correct field in one result selection. Compare with baseline and identify whether observations came from a person, agent or script. |
| Loading cost | Compare requests, transferred CSS/JS and time to usable controls and search results under matched conditions. Record medians from at least five runs per measured case. No duplicate React, no full workspace assets on unrelated screens and no chart or motion bundle on a short form. Any small command registration is accounted for separately. |
| Regression decision | Meet the recorded tolerances for each task and host. Explain any added bytes by feature. Resolve regressions and repeat affected checks. Claim a speed or findability gain only where measured. Automated timings alone cannot establish human preference. |

**Exit evidence** — Attach the three rendered references, task outcomes, before
and after measurements and reviewed exceptions to the exact candidate. Keep
walkthroughs and expected answers outside raw evaluator inputs.

## R17.7

**Prove that the Skill chooses the right design.**

- Run fresh isolated prompts for short, advanced, operational and hybrid cases,
  plus an audit-only request, an older host, a restricted role and a compatible
  independent dashboard. Review actual responses against the decisions above.
  Require correct component scope, fallbacks and approval order without
  unrequested migrations, dependencies or global changes.
- Recheck product and package routing, Markdown links, existing WordPress saves,
  discovery, conflict recovery, icon safeguards and the affected evidence
  validators. Bind changed guidance and fixtures to fresh records. Preserve
  historical hashes and results. Verify both portable packages offline,
  including access to the intended guidance and exclusion of evaluation assets.
- Summarize selected components, rejected alternatives, host versions,
  measured trade-offs and limits. Mark an optional path inapplicable only with
  a reason and a tested alternative. An untested feature cannot be advertised
  as supported.

**Exit evidence** — All preceding entries have dated acceptance. The combined
review links source, rendered results, behavior checks and package verification,
with no unresolved required failures. Delivery needs its own authority.

## References for implementation

Recheck the public APIs and actual host exports when selecting a component.
These links are research inputs. No package or service is required by this plan.

- [WordPress package selection](https://developer.wordpress.org/block-editor/contributors/design/design-system-packages/),
  [component examples](https://wordpress.github.io/gutenberg/) and
  [admin theming](https://make.wordpress.org/core/2026/07/31/design-system-theming-in-wordpress-7-1/).
- [Command registration](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-commands/),
  [DataViews](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-dataviews/)
  and [the DataForm settings example](https://developer.wordpress.org/news/2026/01/how-to-use-dataform-to-create-plugin-settings-pages/).
- [Design System MCP](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-design-system-mcp/)
  may assist the author with component lookup in R17.1. Official documentation
  and version-matched examples remain sufficient without it. Keep this optional
  tool outside the plugin, portable Skill dependencies and specialist registry.
