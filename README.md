![UI/UX Skill: responsive interfaces, design tokens and a living design handbook. Created by Pooya Hayati.](docs/images/ui-ux-skill-hero.png)

# UI/UX Skill

[![Validate](https://github.com/pooyahayati/UI-UX-Skill/actions/workflows/validate-skill.yml/badge.svg)](https://github.com/pooyahayati/UI-UX-Skill/actions/workflows/validate-skill.yml)
![Version](https://img.shields.io/badge/version-3.8.0-blue)
![License](https://img.shields.io/badge/license-MIT-green)

A product-aware **UI/UX Head** for designing, auditing and improving real interfaces. Works standalone or as a bounded specialist under an engineering Head.

Source version: **v3.8.0** · Skill slug: `ui-ux-skill` · [Latest published release](https://github.com/pooyahayati/UI-UX-Skill/releases/latest)

## Product coverage

| Product | Focus |
| --- | --- |
| **Website** | Navigation, content hierarchy, conversion/trust, SEO-aware structure and accessible responsive pages. |
| **Dashboard** | Decision hierarchy, trustworthy metrics, tables/charts, filters, live states and role-aware work queues. |
| **Web Application** | Routed workflows, URL/state continuity, drafts, forms, recovery, keyboard/focus and permission-facing UX. |
| **Mobile Application** | iOS/Android/cross-platform adaptation, touch, lifecycle/offline behavior and accessible adaptive layouts. |
| **WordPress Plugin / Admin UI** | Task-based settings and discovery, coherent internal pages, version-aware native controls, reliable saving, onboarding, diagnostics, capabilities and Multisite. |
| **Shared foundation** | Shared UI Rules, Design System tokens/themes/states, responsive/RTL behavior and bounded appearance governance. |

Inactive Product Packs are not preloaded. Only the active product's modules and scope-relevant shared rules are loaded. For Persian-facing UI, `persian-writing` is required; it is the only external specialist.

The [WordPress Admin Design System](skills/ui-ux-skill/references/products/wordpress-plugin.md)
keeps independent saves separate in short forms. In larger settings screens,
search and direct links take users to fields they can access without losing edits.
Operational pages preserve filters, page and keyboard focus when returning from a record.
See the [synthetic admin examples and evidence](evals/wordpress-settings/README.md).

[shadcn/ui](skills/ui-ux-skill/references/shadcn-ui.md) is the dashboard component-foundation default unless the user explicitly chooses otherwise. The guide personalizes components to the product's approved foundations, with RTL, dark-mode, mobile and owner-control guidance. Existing stacks and host constraints remain protected; this default does not authorize automatic migration.

[Interactive motion guidance](skills/ui-ux-skill/references/interactive-motion.md) uses CSS first, with Motion and selected Animate UI components only when the product needs them. It covers accessible reduced/off behavior and bounded owner motion presets, not mandatory animation dependencies or an installed settings engine.

[Icon guidance](skills/ui-ux-skill/references/implementation-strategies.md#icons) adds optional Aria Icons discovery and meaningful morphicons state pairs. Existing families, asset licenses, accessible controls and owner/user/OS motion preferences remain authoritative. Visual critique emphasizes task evidence and small verifiable improvements while preserving useful existing designs.

New or explicitly redesigned plugin-owned WordPress settings use stable public `@wordpress/components`, including short forms. The [scoped component guide](skills/ui-ux-skill/references/products/wordpress/components.md) preserves existing storage, permissions and other surfaces; an audit or narrow fix does not authorize migration. [Real-admin examples and evidence](evals/wordpress-settings/README.md) show the bounded behavior.

## Design workflow

1. Inspect the product, audience and settled decisions; ask focused questions and recommend suitable defaults.
2. Maintain one living `DESIGN.md`. Review one responsive primary-language/direction sample using approved foundations.
3. Refine and approve that revision, then review required dark mode or record an evidenced light-only applicability decision. Reuse an approved primary-dark treatment. Add a second language/layout only after that theme gate, when needed and authorized.
4. Implement and validate the affected workflow. In-scope products with admin can use prepared, permissioned appearance/font/icon controls.

Material Design is [optional and product-personalized](skills/ui-ux-skill/references/material-design.md), not a universal default or automatic library choice. Existing stack, permissions, business logic and user data remain protected. Guidance and synthetic fixtures are not a turnkey production theme/admin engine.

## Quick use

Codex: `$ui-ux-skill` · Claude Code: `/ui-ux-skill`

Example: “Use this Skill to inspect our web app and improve the mobile visit form without changing its workflow or permissions.”

## Documentation

- [How to Install / Update](INSTALL.md)
- [Roadmap](ROADMAP.md) — current status, completed stages, evidence and next action
- [Updates & Changelog](CHANGELOG.md) — concise releases and linked history
- [Skill Specification](skills/ui-ux-skill/SKILL.md) — canonical behavior and conditional routing
- [Product Registry](skills/ui-ux-skill/product-types.json) · [Shared UI Registry](skills/ui-ux-skill/shared-rules.json) · [Design System Registry](skills/ui-ux-skill/design-system.json)
- [Specialist Routing](skills/ui-ux-skill/references/specialist-routing.md)
- [Evaluation guide](evals/README.md) — raw inputs, checks, results and limitations
- [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Support](SUPPORT.md)

## Project status

The current focus is stability, bug fixes and usability improvements. See the [Roadmap](ROADMAP.md) for development status and scope, or [Contributing](CONTRIBUTING.md) to propose a change.

## Author and license

Pooya Hayati · [Website](https://pooyahayati.com) · MIT
