# WordPress settings components

Use only through [settings](settings.md) for plugin-owned settings/configuration
inside `wp-admin`. This is the owner's settings design convention, not a claim
that WordPress requires every plugin or administration screen to use this library.

Stable public `@wordpress/components` controls are required for new and authorized
redesigned settings, even a short form. Preserve existing option keys, storage,
Settings API/REST contracts and server-side permissions. Audit/narrow-fix authority
does not imply a full component migration.

Use semantic HTML for headings and layout. For an actual component gap, record
the need and compatible native composition; size alone is not a gap. Do not copy
experimental/private APIs or assume the newest handbook proves minimum-version
support. Verify the chosen controls/props in the real supported admin context.

Official implementation sources:

- [Components package and WordPress styles](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-components/)
- [Plugin-page integration example](https://developer.wordpress.org/news/2024/03/how-to-use-wordpress-react-components-for-plugin-pages/)

## Choose by data and task

| Need | Stable public candidate | Check before use |
| --- | --- | --- |
| Short free text, email or technical value | `TextControl` | Persistent `label`, controlled `value`/`onChange`, meaningful `help`, native input type/direction and associated errors |
| Boolean setting | `ToggleControl` or `CheckboxControl` | Controlled value, consequence and dependency explanation; do not erase a disabled dependent value |
| Small known choice set | `SelectControl` or `RadioControl` | Actual option labels/values and the current selection; avoid a custom dropdown |
| Save, retry, cancel or reset action | `Button` | Explicit action/scope, supported variant, busy/disabled semantics and duplicate-submit protection |
| Durable local status or validation summary | `Notice` | Severity, accessible announcement, persistence and links to affected fields; not toast-only recovery |
| Genuinely secondary settings | Version-appropriate disclosure | Current Panel guidance targets the block inspector; inspect `CollapsibleCard` availability or use a documented compatible native composition. Retained `PanelBody` fixtures do not make it a universal admin-page default. |
| Find a setting in complex configuration | `SearchControl` | Accessible name, controlled value and verified props; curated results, capability filtering, reveal/focus and draft preservation belong to the application |
| Consequential confirmation | `Modal` | Clear scope, title/close callback, initial/contained focus and return focus; use only when consequence warrants it |
| Async wait | `Spinner` with status text | Loading is not a completed or measurable-progress claim |

This is a task-oriented shortlist, not an exhaustive component catalog. Use
ordinary headings/sections for a short form; components do not require tabs or
cards. Read official component documentation only for controls actually needed.

Public availability does not establish stability. The current `@wordpress/ui`
README labels it experimental and it is not a drop-in `window.wp` replacement;
preserve the approved settings convention instead of automatic migration.
Optional `@wordpress/theme` semantic tokens/ThemeProvider are distinct from a site
theme or its JSON configuration. Use only verified public tokens/exports with scoped styles;
installing a newer package does not update an older host's provided runtime.

Build visual hierarchy from the handbook: readable labels/help, purposeful
sections, restrained borders/radius, explicit save scope and coherent status,
focus and disabled states. Avoid decorative cards, oversized headings or excessive
whitespace that slow scanning. Keep reusable values in bounded semantic tokens;
owner controls are conditional on existing product scope and cannot change host
chrome or weaken accessibility. A modern component alone is not a usable page.

## Compatibility and assets

### Runtime decision table

Checked the no-build admin context on WordPress 6.8 and 7.2 on 2026-12-20.
An observed export establishes availability on that page only. Match your own
product's supported hosts and inspect actual scripts and styles before use.

| Need | Public surface and assets | Observed choice and fallback |
| --- | --- | --- |
| Ordinary settings | `wp-components` JS and CSS, `wp-element` JS | Both hosts offer TextControl, ToggleControl, Button and Notice. Keep semantic headings. Card, CardHeader and CardBody are available for genuinely distinct tasks. |
| Find or choose | SearchControl, Navigator, ComboboxControl, FormTokenField in the same component package | Exports present on both. Use search for several topics, plain navigation and a labeled select for short known lists. Verify advanced control behavior separately. |
| Quick destination | Existing [command palette](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-commands/) and `wp-commands` script/style | useCommand available on 7.2 here. On 6.8 the page has no palette. Keep search and deep links. Never load an editor to add a shortcut. |
| Local theme | `@wordpress/theme` ThemeProvider with matching theme styles and optional `@wordpress/admin-ui` getAdminThemeColors | Provider observed only on 7.2. No verified shared color helper across hosts. Keep scoped product tokens. Never set a document-wide provider. |
| Experimental disclosure | Verify public status and matching assets of `@wordpress/ui` Tabs or CollapsibleCard before considering either | No shared tested global. Use headings, simple navigation or native details. No package install for appearance. |

Use the official component reference or an already approved Design System MCP
lookup for component questions. Neither is an application dependency.

Derive the minimum WordPress/PHP versions from the product. Record each selected
control, important props, minimum/current host versions, source verification date
and actual runtime result. Check the matching core implementation when current
handbook examples use newer props. Avoid `__experimental*`, private exports and
`__next*` opt-in behavior as the default compatibility strategy. A stable export
can still have version-specific styling or warnings; inspect rather than suppress.

An explicitly verified public styling-transition flag can be a bounded exception:
record its reason and test it on both supported hosts. The WPS specimen adopts
`__next40pxDefaultSize` and `__nextHasNoMarginBottom` on the applicable basic
controls after inspecting core 6.8/7.1.3 and their deprecation notices. This does
not permit experimental controls, unknown flags or warning suppression.

For a bundled build, use the existing stack and dependency-extraction tooling so
WordPress supplies its registered shared dependencies. Load the generated asset
metadata with the same built entry; do not ship another React runtime or assume an
editor screen loaded the dependencies already. For a small no-build script using
the public `wp.components`/`wp.element` globals, explicitly declare the handles
it uses in its maintained asset metadata. This is a valid bounded integration,
not a request to introduce Node tooling into every PHP plugin.

Enqueue scripts on the owned settings hook only, and make `wp-components` a style
dependency. Add translation loading for the actual script handle/domain when
using WordPress i18n. Deliver an installable built plugin to administrators; they
must not run its development build. Scope layout CSS to the owned surface using
logical properties and approved tokens; do not restyle the global admin shell.

For dialogs/popovers, inspect portal content outside the root: document language,
direction, inherited typography, component styles, z-index and focus. `Popover`
normally appends content to the body; use a verified `Popover.Slot` only if the
product needs a deliberate portal location. Root-only selectors cannot certify
portal styling. Never enable Gutenberg merely to make ordinary settings work.

## Preserve the submission contract

Components are presentation and interaction. Keep existing Settings API form
submission when it meets the product contract; use an existing async endpoint
only when appropriate. Do not invent REST routes, option-key migrations or a new
privilege model because controls render in React. Server capability checks,
nonces, validation/sanitization and truthful save outcomes remain required.

Follow [settings recovery](settings.md#save-model) for initial-load errors,
section preservation, edits during saving, uncertain commits and concurrent
administration. Stored-secret masking is not a connected-service success claim.

## Verification record

Official package/control/element documentation was checked 2026-10-10. Concrete
runtime support must be checked per product; this date is not a permanent version
pin or universal compatibility guarantee. The repository's WPS specimen targets
WordPress 6.8 and the execution-time stable 7.1.3 for the basic public controls
above. Its runtime evidence does not certify every component/prop in the library.

Additional official sources:

- [TextControl](https://developer.wordpress.org/block-editor/reference-guides/components/text-control/)
- [ToggleControl](https://developer.wordpress.org/block-editor/reference-guides/components/toggle-control/)
- [Button](https://developer.wordpress.org/block-editor/reference-guides/components/button/)
- [Notice](https://developer.wordpress.org/block-editor/reference-guides/components/notice/)
- [Panel](https://developer.wordpress.org/block-editor/reference-guides/components/panel/)
- [Modal](https://developer.wordpress.org/block-editor/reference-guides/components/modal/)
- [Element public runtime](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-element/)
- [Dependency extraction](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-dependency-extraction-webpack-plugin/)
- [SearchControl](https://developer.wordpress.org/block-editor/reference-guides/components/search-control/)
- [DataViews and DataForm](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-dataviews/)
- [Design-system selection](https://developer.wordpress.org/block-editor/contributors/design/design-system-packages/)
- [Theme and token boundaries](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-theme/)
- [UI package stability](https://developer.wordpress.org/block-editor/reference-guides/packages/packages-ui/)

These additional decisions were reviewed against official sources on 2026-11-01.
The R12 fixture verifies `SearchControl` and its margin-transition flag on its
actual 6.8/7.1.3 hosts. DataViews/DataForm, ThemeProvider, CollapsibleCard and the
experimental UI package are decision routes, not installed or runtime-certified
dependencies of this specimen. Recheck selected controls at implementation time.

Library usage is not visual, accessibility or data-preservation acceptance. Apply
the existing settings interaction and host-context checks before completion.
