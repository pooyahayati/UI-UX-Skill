# UI/UX Skill Roadmap

The live work queue is below. Completed work is summarized in [history](#completed-history); detailed execution and release evidence stays in the dated archives.

## Current state

| Item | State |
| --- | --- |
| Updated | 2026-12-20 |
| Released baseline | [v3.8.1](https://github.com/pooyahayati/UI-UX-Skill/releases/tag/v3.8.1) with public assets and managed local installation verified 2026-12-20 |
| Current workstream | R18 complete · eight audit findings addressed |
| Acceptance | [R18 local verification and limits](docs/R18_EXECUTION.md) |
| Completed R18 packages | 6 of 6 |
| Active R18 package | None |
| Next R18 package | None |
| R18 execution authority | [Corrections](docs/R18_EXECUTION.md#authority) and [delivery](docs/releases/3.8.1.md#authority) |
| Completed R17 packages | 7 of 7 |
| Active R17 package | None |
| Next R17 package | None |
| R17 execution authority | [Owner-authorized local implementation and tests](docs/R17_EXECUTION.md#authority) |
| Completed R16 packages | 7 of 7 |
| Active R16 package | None |
| Next R16 package | None |
| R16 execution authority | [Owner-authorized local implementation and tests](docs/R16_EXECUTION.md#authority) |
| Completed R15 packages | 3 of 3 |
| Active R15 package | None |
| Next R15 package | None |
| R15 execution authority | [Owner-authorized R15 implementation](docs/R15_EXECUTION.md#authority) |
| Completed R14 packages | 3 of 3 |
| Active R14 package | None |
| Next R14 package | None |
| R14 execution authority | [Owner-authorized implementation and delivery](docs/R14_EXECUTION.md#authority) |
| Completed R13 packages | 4 of 4 |
| Active R13 package | None |
| Next R13 package | None |
| R13 execution authority | [Owner-authorized R13 implementation](docs/R13_EXECUTION.md#authority) |
| Completed R12 packages | 6 of 6 |
| Active R12 package | None |
| Next R12 package | None |
| R12 execution authority | [Owner-authorized R12 implementation](docs/R12_EXECUTION.md#authority) |
| Completed R11 packages | 3 of 3 |
| Active R11 package | None |
| Next R11 package | None |
| Completed WPS packages | 7 of 7 |
| Active WPS package | None |
| Next WPS package | None |
| Execution authority | Earlier decisions cover their recorded work only. See [WPS](evals/wordpress-settings/EXECUTION.md) and the separate authority entries above. |
| Accountable role | Engineering lead / maintainer; one implementation writer |
| Delivery | [3.8.1 merged, published and installed locally](docs/releases/3.8.1.md#publication) |

## R18 audit remediation

| Package | Deliverable | Status | Entry condition | Acceptance evidence |
| --- | --- | --- | --- | --- |
| R18.1 | Preserve unsent edits and independent failures | Completed | Owner instruction to implement R18.1 | [2026-12-20 Save and recovery](docs/R18_EXECUTION.md#r181) |
| R18.2 | Handle revoked settings access | Completed | Accepted R18.1 | [2026-12-20 Denied reads and writes](docs/R18_EXECUTION.md#r182) |
| R18.3 | Respect user focus after delayed validation | Completed | Accepted R18.2 | [2026-12-20 Field and section navigation](docs/R18_EXECUTION.md#r183) |
| R18.4 | Find authorized settings by label and task | Completed | Accepted R18.3 | [2026-12-20 Bilingual search](docs/R18_EXECUTION.md#r184) |
| R18.5 | Verify design approvals and theme scope | Completed | Accepted R18.4 | [2026-12-20 Independent responses and Material checks](docs/R18_EXECUTION.md#r185) |
| R18.6 | Match the published preview to the reviewed base | Completed | Accepted R18.5 | [2026-12-20 Two-owner recovery](docs/R18_EXECUTION.md#r186) |

## R17 WordPress Admin Design System

Improve how administrators find, understand and change settings, then return to their work. Keep the existing WordPress route and design approval sequence.

Work in priority order under the [execution decision](docs/R17_EXECUTION.md#authority). This table is the only R17 status ledger.

| Package | Deliverable | Status | Entry condition | Acceptance criteria |
| --- | --- | --- | --- | --- |
| R17.1 | Classify screens and establish a baseline | Completed | Owner instruction to implement R17.1 | [2026-12-20 Host matrix and comparison baseline](docs/R17_EXECUTION.md#r171) |
| R17.2 | Visual foundations and short settings | Completed | Accepted R17.1 | [2026-12-20 Two independent settings actions](docs/R17_EXECUTION.md#r172) |
| R17.3 | Advanced settings and direct navigation | Completed | Accepted R17.2 | [2026-12-20 Search, commands and permissions](docs/R17_EXECUTION.md#r173) |
| R17.4 | Operational lists, details and reporting | Completed | Accepted R17.3 | [2026-12-20 Record selection and recovery](docs/R17_EXECUTION.md#r174) |
| R17.5 | Interaction feedback, icons and motion | Completed | Accepted R17.4 | [2026-12-20 Keyboard, status and motion](docs/R17_EXECUTION.md#r175) |
| R17.6 | Rendered examples, usability and speed | Completed | Accepted R17.5 | [2026-12-20 Measured comparison and rendered references](docs/R17_EXECUTION.md#r176) |
| R17.7 | Verify Skill behavior and integration | Completed | Accepted R17.6 | [2026-12-20 Integration and independent responses](docs/R17_EXECUTION.md#r177) |

## R16 audit remediation

| Package | Deliverable | Status | Entry condition | Acceptance evidence |
| --- | --- | --- | --- | --- |
| R16.1 | Isolate raw evaluation inputs | Completed | Owner instruction to implement R16.1 | [2026-12-13 Input isolation](docs/R16_EXECUTION.md#r161) |
| R16.2 | Save active WordPress settings only | Completed | Accepted R16.1 | [2026-12-13 Two-host saves](docs/R16_EXECUTION.md#r162) |
| R16.3 | Bind publication to the previewed draft | Completed | Accepted R16.2 | [2026-12-13 Preview and recovery](docs/R16_EXECUTION.md#r163) |
| R16.4 | Preserve icon state and motion policy on degraded responses | Completed | Accepted R16.3 | [2026-12-13 Browser recovery](docs/R16_EXECUTION.md#r164) |
| R16.5 | Verify WordPress evidence and rendered Persian weights | Completed | Accepted R16.4 | [2026-12-13 Producer and capture checks](docs/R16_EXECUTION.md#r165) |
| R16.6 | Match Material pages, revisions and decisions | Completed | Accepted R16.5 | [2026-12-13 Artifact checks](docs/R16_EXECUTION.md#r166) |
| R16.7 | Verify release source and tag | Completed | Accepted R16.6 | [2026-12-13 Isolated release checks](docs/R16_EXECUTION.md#r167) |

## R15 post-R14 audit remediation

**Owner decision, 2026-11-02:** prepare prioritized corrections for the three documented audit findings, with explicit acceptance criteria; **do not implement yet**. This authorizes the roadmap and [detailed plan](docs/R15_AUDIT_REMEDIATION.md) only. Prior R14 delivery authority does not extend to this workstream.

All three findings are confirmed, Medium severity: one evidence-validation gap and two bounded icon-specimen defects. The specimen is excluded from the portable Skill; these findings do not establish a deployed-product defect or corruption of current reports. This table is the **only live R15 progress ledger**.

**Superseding implementation decision, 2026-11-02:** execute R15.1 through R15.3 in order. The [execution record](docs/R15_EXECUTION.md#authority) owns this bounded implementation and verification authority; publication and installation remain separate.

**Superseding delivery decision, 2026-11-02:** the owner also authorized commit/push, merge, publication and local installation. [Release 3.7.1](docs/releases/3.7.1.md#authority) records this separate delivery scope, completed publication and verified local update.

| Package | Deliverable | Status | Entry condition | Acceptance / next action |
| --- | --- | --- | --- | --- |
| R15.1 | Reject duplicate JSON fields throughout R14 evidence loading | Completed | Owner instruction to implement R15.1 | [2026-11-02 JSON acceptance](docs/R15_EXECUTION.md#r151) |
| R15.2 | Restore icon interaction after back/forward-cache navigation | Completed | Accepted R15.1 | [2026-11-02 LIFE acceptance](docs/R15_EXECUTION.md#r152) |
| R15.3 | Keep the initial static fallback truthful when appearance loading fails | Completed | Accepted R15.2 | [2026-11-02 FALL and combined acceptance](docs/R15_EXECUTION.md#r153) |

Stages were executed in order, with dated evidence for each failure scenario and protected behavior. Historical reports remain intact; new runtime results bind their actual source. No product redesign, new dependency, provider migration or additional owner font/design review was introduced.

**Next action:** none within R15 or its authorized delivery. [Combined acceptance](docs/R15_EXECUTION.md#combined-review) records implementation checks and limitations; [3.7.1 delivery](docs/releases/3.7.1.md) records merge, publication and the verified local update.

## R14 bounded quality-gap corrections

**Owner decision, 2026-11-02:** prepare prioritized corrections for the evidenced viewport-validation gap, targeted visual-critique improvements from Impeccable and Interface Design, and optional Aria Icons / morphicons guidance. **Preserve the Skill's purpose and existing workflow.** This authorizes planning/documentation only, not implementation or delivery.

**Superseding execution/delivery decision, 2026-11-02:** implement all three packages in order, then merge, release and update the local Skill. The [execution record](docs/R14_EXECUTION.md#authority) preserves the bounded authority; existing design and font decisions stay settled.

The [R14 plan](docs/R14_AUDIT_REMEDIATION.md) records the reproduction, selected-source boundaries, protected decisions, permitted file areas and observable acceptance criteria. Only the first package fixes a confirmed defect; the other two are bounded improvement proposals whose benefit must be demonstrated. This is the **closed R14 progress ledger**. The subsequent audit findings are tracked separately in [R15](#r15-post-r14-audit-remediation), without rewriting historical acceptance.

| Package | Deliverable | Status | Entry condition | Acceptance / next action |
| --- | --- | --- | --- | --- |
| R14.1 | Reject missing or contradictory legacy viewport evidence | Completed | Owner instruction to implement R14.1 | [2026-11-02 VIEW acceptance](docs/R14_EXECUTION.md#r141) |
| R14.2 | Strengthen existing visual critique with selected, product-relevant criteria | Completed | Accepted R14.1 | [2026-11-02 CRIT acceptance](docs/R14_EXECUTION.md#r142) |
| R14.3 | Add optional icon discovery and bounded state-morph guidance | Completed | Accepted R14.2 | [2026-11-02 ICON acceptance](docs/R14_EXECUTION.md#r143) |

Execute in this order under the recorded instruction. Each package needs its own scoped checks and dated acceptance; prerequisites, active/next package and counts move together. No new workflow, Product Pack, external specialist, mandatory tool, competing design handbook or appearance engine is planned. Research references do not become installed specialists.

| Delivery step | Status | Evidence |
| --- | --- | --- |
| Exact-head checks and merge | Completed | [PR #53](https://github.com/pooyahayati/UI-UX-Skill/pull/53); [integration](docs/releases/3.7.0.md#integration-and-publication) |
| Main workflow and published-artifact verification | Completed | [Release 3.7.0](https://github.com/pooyahayati/UI-UX-Skill/releases/tag/v3.7.0); [downloaded artifacts](docs/releases/3.7.0.md#published-artifacts) |
| Managed local update and recoverable backup | Completed | [Installation and compatibility](docs/releases/3.7.0.md#managed-local-installation) |

**Next action:** none within the original R14 or its [3.7.0 delivery](docs/releases/3.7.0.md). The new [R15 plan](#r15-post-r14-audit-remediation) tracks the bounded follow-up; accepted fonts/designs and historical evidence remain preserved.

## R13 audit remediation

**Owner decision, 2026-11-01:** update the roadmap for the four documented findings from the post-3.6.0 audit, with prioritized steps and explicit acceptance criteria. This authorizes planning/documentation only. The [R13 plan](docs/R13_AUDIT_REMEDIATION.md) records the audit baseline, reproductions, protected scope, file boundaries, verification and evidence-succession rules. No implementation, version change or delivery action is part of this planning checkpoint.

**Superseding execution decision, 2026-11-01:** the owner requested R13.1 through R13.4 in order, with a report after each stage. This authorizes the planned corrections, tests and existing synthetic local host checks; no new publication or active installation. [Execution record](docs/R13_EXECUTION.md#authority).

All four findings have Medium severity: one reproduced specimen defect, one demonstrated evidence-validation gap and two confirmed guidance inconsistencies. Historical R12 records remain intact; they do not prove the new failure scenarios passed. This is the **closed R13 progress ledger**; the later bounded follow-up is tracked separately in [R14](#r14-bounded-quality-gap-corrections).

| Package | Deliverable | Status | Entry condition | Acceptance / next action |
| --- | --- | --- | --- | --- |
| R13.1 | Preserve section errors and reject stale validation feedback | Completed | Owner instruction to implement R13.1 | [2026-11-01 ERR acceptance](docs/R13_EXECUTION.md#r131) |
| R13.2 | Reject contradictory runtime-evidence metadata and missing host coverage | Completed | Accepted R13.1 | [2026-11-01 EVD acceptance](docs/R13_EXECUTION.md#r132) |
| R13.3 | Route operational component advice to the correct WordPress surface | Completed | Accepted R13.2 | [2026-11-01 ROUTE acceptance](docs/R13_EXECUTION.md#r133) |
| R13.4 | Allow an evidenced dark-not-applicable path to authorized secondary review | Completed | Accepted R13.3 | [2026-11-01 THEME acceptance](docs/R13_EXECUTION.md#r134) |

Execute in priority order after authorization, with one active package. Completion requires dated, source-bound acceptance for that package and its prerequisites; unavailable checks stay open. Preserve original WPS/R11/R12 evidence and use explicit successors for changed current inputs. A planning document or greener metadata check is not implementation or behavioral acceptance.

**Superseding delivery decision, 2026-11-01:** the owner authorized committing, pushing and merging R13, publishing a new release and updating the local Skill. This supersedes the delivery exclusion at the implementation checkpoint, within the [3.6.1 scope](docs/releases/3.6.1.md#authority).

| Delivery step | Status | Evidence |
| --- | --- | --- |
| Source/package checks, exact-head PR validation and merge | Completed | [PR #51](https://github.com/pooyahayati/UI-UX-Skill/pull/51); [integration evidence](docs/releases/3.6.1.md#integration-and-publication) |
| Main release workflow, tag and actual downloaded artifacts | Completed | [Published artifacts](docs/releases/3.6.1.md#published-artifacts) |
| Managed local update, exact backup and Head compatibility | Completed | [Installation evidence](docs/releases/3.6.1.md#managed-local-installation) |

**Next action:** none within R13 implementation or its [3.6.1 delivery](docs/releases/3.6.1.md). Future changes need their own scope; no repeated owner font/design approval remains.

## R12 WordPress admin design and settings findability

**Owner decision, 2026-11-01:** prepare the roadmap for attractive, coherent, modern plugin-owned settings and internal admin pages where administrators can find a setting, understand its effect and save it without unnecessary searching. This authorizes the plan and acceptance criteria only. It does not reopen the completed WPS/R11 work or extend their delivery permissions.

The [R12 plan](docs/R12_WORDPRESS_ADMIN_DESIGN.md) owns its original scope, file boundaries, protected behavior, verification and package exits. This is the closed R12 status ledger. The later audit findings are tracked separately in [R13](#r13-audit-remediation), without rewriting historical acceptance.

**Superseding execution decision, 2026-11-01:** the owner requested R12.1 through R12.6 in order. This authorizes the bounded implementation, synthetic local WordPress host checks and acceptance work described in the plan. It supersedes planning-only authority for R12; publication and installation remain outside this instruction. [Execution record](docs/R12_EXECUTION.md#authority).

| Package | Deliverable | Status | Entry condition | Acceptance / next action |
| --- | --- | --- | --- | --- |
| R12.1 | Scoped baseline, surface routing and task inventory | Completed | Owner instruction to implement R12; received 2026-11-01 | [2026-11-01 A1 acceptance](docs/R12_EXECUTION.md#r121) |
| R12.2 | Task-based organization, navigation and settings search | Completed | Accepted R12.1 | [2026-11-01 A2 acceptance](docs/R12_EXECUTION.md#r122) |
| R12.3 | Visual foundations and version-aware component selection | Completed | Accepted R12.2 | [2026-11-01 A3 acceptance](docs/R12_EXECUTION.md#r123) |
| R12.4 | Representative rendered settings and internal-page patterns | Completed | Accepted R12.3 | [2026-11-01 A4 acceptance](docs/R12_EXECUTION.md#r124) |
| R12.5 | Findability, behavior and regression evaluation | Completed | Accepted R12.4 | [2026-11-01 A5 acceptance](docs/R12_EXECUTION.md#r125) |
| R12.6 | Combined acceptance and reviewable delivery handoff | Completed | Accepted R12.5 | [2026-11-01 A6 acceptance and local handoff](docs/R12_EXECUTION.md#r126) |

**Delivery decision, 2026-11-01:** the owner authorized committing, pushing and merging R12, publishing a new release and updating the local Skill. This supersedes the delivery exclusion above, within [the 3.6.0 scope](docs/releases/3.6.0.md#authority).

| Delivery step | Status | Evidence / next action |
| --- | --- | --- |
| Candidate metadata, compatibility, package and native security checks | Completed | [Candidate and final source evidence](docs/releases/3.6.0.md#candidate-verification) |
| Commit, push, exact-head PR checks and merge | Completed | [PR #49](https://github.com/pooyahayati/UI-UX-Skill/pull/49); [integration evidence](docs/releases/3.6.0.md#integration-and-publication) |
| Main workflow, release/tag and actual downloaded artifacts | Completed | [Published download verification](docs/releases/3.6.0.md#published-artifacts) |
| Managed local update and recoverable backup | Completed | [Installation and compatibility](docs/releases/3.6.0.md#managed-local-installation) |

**Next action:** none within the original R12 delivery; the separately scoped [R13 corrections](#r13-audit-remediation) are tracked above. No fixed UI template, extra language, automatic dark theme, framework migration or new external design specialist is implied. The existing settings-only `@wordpress/components` requirement is preserved.

## R11 audit remediation

**Owner decision, 2026-10-16:** update the roadmap for the three findings from the latest deep audit and prepare step-by-step fixes with explicit acceptance criteria. This instruction authorizes planning/documentation only. Implementation starts with a subsequent instruction; earlier release/install permissions retain their original completed scope and are not extended to R11.

**Superseding execution decision, 2026-10-16:** the owner explicitly authorized R11.1 through R11.3 in order, followed by merge, a new release, then a managed local update of this Skill. This supersedes the planning-only restriction for R11, not its acceptance criteria. Branch/commit/push/PR operations are included in that delivery; unrelated skills, production sites and product dependencies remain outside scope. Preserve local Head integration and a recoverable installation backup. [Execution evidence](docs/R11_EXECUTION.md) records checks and stage acceptance.

The [R11 implementation plan](docs/R11_AUDIT_REMEDIATION.md) contains the audited baseline, finding evidence, affected paths, protected contracts, observable acceptance and required checks. Two findings are confirmed defects; the third is a behavioral-test coverage risk, not a demonstrated routing/motion defect. This table is the closed R11 status ledger.

| Package | Deliverable | Status | Entry condition | Acceptance / next action |
| --- | --- | --- | --- | --- |
| R11.1 | Preserve peer changes during WordPress specimen conflict recovery | Completed | Accepted 2026-10-16 | [21 real-admin observations, handler/model regressions and 14 integrity tests](docs/R11_EXECUTION.md#r111) |
| R11.2 | Include the license notice in every standalone distribution path | Completed | Accepted 2026-10-16 | [Notice, package/direct-stage verification and regressions](docs/R11_EXECUTION.md#r112) |
| R11.3 | Add repeatable behavioral evaluation for shadcn/ui and interactive motion | Completed | Accepted 2026-10-16 | [13 independent outputs, 27 criteria and 15 negative/integrity tests](docs/R11_EXECUTION.md#r113) |

Execute in the listed priority order, one active package at a time. A package is complete only with its recorded acceptance evidence, not because its implementation or plan exists. An unavailable required check remains unverified; unrelated passing checks cannot substitute for it. If a blocked check requires resequencing independent work, record the reason and actual active/next package without marking the blocked package complete.

**Next action:** none within R11. [Release evidence](docs/releases/3.5.1.md) records the completed candidate, integration, publication and installation checks against the [closeout gates](docs/R11_AUDIT_REMEDIATION.md#combined-acceptance-and-delivery-boundary). Future changes need their own scope; the five unselected behavioral prompts remain explicitly unexecuted, not a hidden R11 completion claim.

## Release 3.5.0

**Owner authorization, 2026-10-16:** commit, push and merge the shadcn/ui and interactive-motion changes, publish a new release, then update this Skill locally. This supersedes the delivery exclusions in the two original source-only decisions below for these additions only. Preserve existing local Head integration and a recoverable backup; do not update unrelated skills or product dependencies. Version 3.5.0 is the additive-feature release after 3.4.0.

| Step | State | Acceptance / evidence |
| --- | --- | --- |
| Final source, metadata, regression and native security verification | Completed | [2026-10-16 candidate checks and limitations](docs/releases/3.5.0.md#local-candidate-checks-2026-10-16) |
| Commit, push, PR checks and merge | Completed | [PR #45](https://github.com/pooyahayati/UI-UX-Skill/pull/45); exact-head CI and merge recorded |
| Automated GitHub release and downloaded-artifact verification | Completed | [Merge/tag, actual downloads and native scan](docs/releases/3.5.0.md#github-publication-and-downloaded-artifacts) |
| Managed local update and closeout | Completed | [91 upstream files, integration, compatibility and retained backup](docs/releases/3.5.0.md#verified-local-installation) |

The release workflow on `main` is the sole publisher for this version. Do not create competing tags or overwrite existing assets. A failed required check stops the affected delivery action; preserve the previous release/install until its replacement is verified.

## Interactive motion

**Owner decision, 2026-10-16:** add the agreed interactive-animation guidance, with Motion and Animate UI chosen by product need and accessibility/owner-setting safeguards. This authorizes the bounded Skill source, documentation and evaluation update; it does not authorize new product dependencies, external specialists, publication or local installation. The shadcn/ui dashboard foundation decision remains valid and separate.

Plan: add one conditionally loaded implementation reference; connect existing motion, implementation, shadcn and appearance routes plus the handbook template; verify selection/no-install cases, reduced/off and owner/user/OS boundaries, protected-source isolation and packaged resource reachability. Preserve historical WPS and shadcn checkpoint evidence; record later changes as a separate exact-parent delta, not an exemption.

| Work | State | Evidence / next action |
| --- | --- | --- |
| Guidance, owner policy and handbook routing | Completed | [Implementation and ten-case source review](evals/motion/REVIEW.md#scenario-review) |
| Source isolation, regression and package checks | Completed | [2026-10-16 checks and limitations](evals/motion/REVIEW.md#verification-record); original historical evidence retained |
| Integration / release / local installation | Completed | Authorized by the later [3.5.0 delivery decision](#release-350); [verified delivery](docs/releases/3.5.0.md) |

Acceptance: compatible products choose the smallest useful motion treatment, not automatic dependencies; explicit choices and existing/native stacks remain authoritative; all claimed consumers honor reduced/off behavior; owner controls are bounded and cannot weaken accessibility; handbook/approval sequencing is preserved. Checks must distinguish Skill guidance from actual product runtime evidence.

## shadcn/ui dashboard default

**Owner decision, 2026-10-16:** add shadcn/ui guidance in the appropriate Skill location and make it the dashboard default unless the user explicitly instructs otherwise. This is the bounded authority for this addition; it supersedes stabilization-only scope for the named change, not for unrelated features or delivery actions.

The Dashboard Product Pack owns default selection. A shared implementation reference owns component adoption, personalization, RTL/dark/mobile checks and owner-control mapping. Explicit user alternatives win; established stacks, scoped repair boundaries and WordPress host requirements remain protected. No new Product Type, external specialist or application dependency is added.

| Work | State | Evidence / next action |
| --- | --- | --- |
| Dashboard default and implementation guide | Completed | [2026-10-16 source/scenario and consumer checks](evals/shadcn/REVIEW.md) |
| Regression and scope preservation | Completed | [2026-10-16 verification and limits](evals/shadcn/REVIEW.md#verification-record); historical WPS evidence retained |
| Integration / release / local installation | Completed | Authorized by the later [3.5.0 delivery decision](#release-350); [verified delivery](docs/releases/3.5.0.md) |

Acceptance: compatible new dashboards choose shadcn/ui without another library-choice question; explicit alternatives and existing-stack/host constraints are respected; templates do not override approved foundations; primary/dark/secondary review stays sequential. [Scoped cases and review](evals/shadcn/REVIEW.md) retain evidence limits.

## WordPress settings extension (WPS)

**Goal:** clearer, reliable plugin-owned settings pages inside `wp-admin`, using stable public `@wordpress/components`, including simple forms. This is not a redesign of all plugin-management screens or other products.

The [detailed implementation plan](docs/WORDPRESS_SETTINGS_ROADMAP.md) owns the original scope, allowed files, scenarios and exit criteria. This is the closed WPS package-status ledger; the new R12 work is tracked separately above.

| Package | Deliverable | Status | Execution prerequisite | Acceptance evidence |
| --- | --- | --- | --- | --- |
| WPS-0 | Baseline, protected files and bounded kickoff | Completed | Owner instruction to execute WPS | [2026-10-10 baseline acceptance](evals/wordpress-settings/EXECUTION.md#wps-0--2026-10-10) |
| WPS-1 | Mandatory components and settings-only routing | Completed | Accepted WPS-0 | [2026-10-10 route acceptance](evals/wordpress-settings/EXECUTION.md#wps-1--2026-10-10) |
| WPS-2 | Task-based layout, visual criteria and reliable saving | Completed | Accepted WPS-1 | [2026-10-10 interaction acceptance](evals/wordpress-settings/EXECUTION.md#wps-2--2026-10-10) |
| WPS-3 | Stable component and compatibility guidance | Completed | Accepted WPS-2 | [2026-10-10 guidance acceptance](evals/wordpress-settings/EXECUTION.md#wps-3--2026-10-10) |
| WPS-4 | Simple and multi-topic specimens in real WordPress admin | Completed | Accepted WPS-3; authorized test environment | [2026-10-10 real-admin acceptance](evals/wordpress-settings/EXECUTION.md#wps-4--2026-10-10) |
| WPS-5 | Behavioral, data-preservation and isolation evaluation; dedicated CI gate | Completed | Accepted WPS-4 | [2026-10-10 evaluation acceptance](evals/wordpress-settings/EXECUTION.md#wps-5--2026-10-10) |
| WPS-6 | Local acceptance, package verification and reviewable handoff | Completed | Accepted WPS-5 | [2026-10-10 local acceptance](evals/wordpress-settings/EXECUTION.md#wps-6--2026-10-10) |

### Original WPS workstream complete

All seven packages and the authorized GitHub release are complete. [Delivery evidence](evals/wordpress-settings/EXECUTION.md#integration-and-publication) includes exact-candidate CI, merge/tag binding, installer smoke checks and independent verification of actual downloads.

The original WPS packages stay closed with their historical evidence. The later specimen conflict defect was corrected separately in [R11.1](#r11-audit-remediation); it does not invalidate the narrower title-conflict test that previously passed or authorize a production-plugin migration. R11 delivery is complete. The new R12 planning decision does not inherit execution or delivery authority from either checkpoint.

## Scope and acceptance rules

- Stabilization maintenance remains the default. WPS execution needs its own bounded instruction; completed R0–R8 and R9 exceptions are not new authority.
- Preserve other product routes, shared rules, permissions, data contracts and approved `DESIGN.md` decisions. No new Product Types, external design specialists, general-purpose page builder or repository-wide framework is authorized.
- The WPS plan permits only named settings behavior, dedicated evaluation support and a narrowly additive CI hook. An out-of-scope need requires a recorded scope decision, not weaker existing checks.
- Keep primary-language/direction approval, the applicable theme gate and authorized secondary-language review sequential. Required dark must be approved; evidenced light-only scope or an already approved primary-dark treatment follows the recorded R13 transition. Existing acceptance remains scoped; do not reopen accepted font tests without a concrete defect.
- Source checks, agent observations, rendered/runtime evidence and owner approval are distinct. Example-product approval is not Skill engineering acceptance.
- Completion does not authorize push/merge, publication, installation or deployment. Preserve user changes; do not infer new delivery permission from historical approvals.
- R11 is bounded to its three audited findings and the tests/documentation needed to verify and deliver them under the explicit execution decision above. It does not reopen completed design approvals or authorize unrelated features.
- R12 plans improvements for plugin-owned settings and internal admin surfaces only. Existing new/redesigned-settings component policy remains intact; other surfaces do not inherit that mandate automatically. Planning is not implementation or delivery authority.
- R13 is limited to the four documented audit findings and their verification. Its implementation acceptance remains intact; the subsequent [3.6.1 delivery decision](docs/releases/3.6.1.md#authority) separately authorizes commit/push/merge, publication and the local update. It does not authorize unrelated changes.
- R14 fills only the three agreed gaps within existing QA, icon and motion boundaries under its explicit [implementation/delivery instruction](docs/R14_EXECUTION.md#authority). External material must support a named product need and add something missing from current guidance; omit duplicates and conflicting prescriptions. Preserve the current workflow, canonical `DESIGN.md`, product defaults, WordPress host rules, owner controls and approval sequence.
- R15 is limited to the three post-R14 audit findings, their regression coverage and source-bound verification under its [implementation decision](docs/R15_EXECUTION.md#authority). Delivery remains outside this instruction. Existing reports remain historical evidence; new checks cannot be backfilled into their original acceptance.

## Completed history

These rows summarize closed work, not pending tasks. Historical limitations and original evidence remain attached to their checkpoint.

| Work | Final state | Evidence |
| --- | --- | --- |
| Original stages 1–6: product packs, shared rules, design system and evaluation | Completed | [Original capability history](docs/archive/ROADMAP-2026-10-06.md#completed-capability-history) |
| R0–R2: controlled kickoff, discovery and living `DESIGN.md` | Completed, 2026-10-04 | [Correction-stage records](docs/archive/ROADMAP-2026-10-09.md#correction-stage-tracker) |
| R3–R4: sequential samples, approval and incremental decisions | Completed, 2026-10-04–05 | [Correction-stage records](docs/archive/ROADMAP-2026-10-09.md#correction-stage-tracker) |
| <a id="r5-executable-checkpoint--2026-10-05"></a><a id="r5-delivery-acceptance--2026-10-05"></a>R5: safe runtime appearance controls | Completed, 2026-10-05 | [Executable scope](docs/archive/ROADMAP-2026-10-06.md#r5-executable-checkpoint--2026-10-05); [acceptance](docs/archive/ROADMAP-2026-10-06.md#r5-delivery-acceptance--2026-10-05) |
| <a id="r6-delivery-acceptance--2026-10-05"></a>R6: editable semantic icons | Completed, 2026-10-05 | [Acceptance](docs/archive/ROADMAP-2026-10-06.md#r6-delivery-acceptance--2026-10-05) |
| <a id="design-evidence-remediation-follow-up"></a>R7–R8: integrated visual quality, evaluation and readiness | Completed, 2026-10-06 | [Acceptance and limits](docs/archive/ROADMAP-2026-10-09.md#acceptance-and-known-limits); [QF01–QF07 evidence](evals/samples/REMEDIATION_PLAN.md) |
| <a id="optional-material-design"></a>R9: optional Material Design | Completed; 6 of 6 packages, 2026-10-06 | [Package records](docs/archive/ROADMAP-2026-10-09.md#r9-package-tracker) |
| <a id="r10-audit-remediation"></a>R10: five audit repairs | Completed; 5 of 5 packages, 2026-10-07 | [Acceptance and integration](docs/archive/ROADMAP-2026-10-09.md#r10-audit-remediation); [detailed regressions](docs/AUDIT_REMEDIATION.md) |
| <a id="release-checkpoint"></a>Releases 3.2.0, 3.2.1 and 3.3.0 | Published; recorded artifact and local-install checks completed | [Release provenance, hashes and limits](docs/archive/ROADMAP-2026-10-09.md#release-checkpoint) |
| Initial WPS planning | Integrated, 2026-10-09; implementation not started | [PR #42](https://github.com/pooyahayati/UI-UX-Skill/pull/42) |
| WPS-0–WPS-6 and release 3.4.0 | Completed and published, 2026-10-10; 7 of 7 packages | [Acceptance, source/runtime limits and release provenance](evals/wordpress-settings/EXECUTION.md); [published package checks](evals/wordpress-settings/RELEASE_PUBLISHED.json) |
| Dashboard shadcn/ui default, optional interactive motion and release 3.5.0 | Completed, merged, published and installed locally, 2026-10-16 | [Exact source, CI, downloaded packages, security and managed-install verification](docs/releases/3.5.0.md) |
| R11.1–R11.3 and corrective release 3.5.1 | Completed, merged, published and installed locally, 2026-10-16; 3 of 3 packages | [Stage acceptance and limits](docs/R11_EXECUTION.md); [PR, CI, published artifacts and managed-install verification](docs/releases/3.5.1.md) |
| R12.1–R12.6 and release 3.6.0 | Completed, merged, published and installed locally, 2026-11-01; 6 of 6 packages | [Stage acceptance and limits](docs/R12_EXECUTION.md); [delivery evidence](docs/releases/3.6.0.md) |
| R13.1–R13.4 and release 3.6.1 | Completed, merged, published and installed locally, 2026-11-01; 4 of 4 packages | [Stage acceptance](docs/R13_EXECUTION.md); [delivery evidence](docs/releases/3.6.1.md) |
| R14.1–R14.3 and release 3.7.0 | Completed, merged, published and installed locally, 2026-11-02; 3 of 3 packages | [Stage acceptance](docs/R14_EXECUTION.md); [delivery evidence](docs/releases/3.7.0.md); later gaps tracked in [R15](#r15-post-r14-audit-remediation) |
| R15.1–R15.3 and patch release 3.7.1 | Completed, merged, published and installed locally, 2026-11-02; 3 of 3 packages | [Stage acceptance](docs/R15_EXECUTION.md); [delivery evidence](docs/releases/3.7.1.md) |
| R16.1–R16.7 and patch release 3.7.2 | All 7 completed, merged, published and installed locally on 2026-12-13 | [Stage acceptance](docs/R16_EXECUTION.md) and [delivery evidence](docs/releases/3.7.2.md) |
| R17.1–R17.7 and release 3.8.0 | All 7 completed, merged, published and installed locally on 2026-12-20 | [Stage acceptance](docs/R17_EXECUTION.md) and [delivery evidence](docs/releases/3.8.0.md) |

The historical five-product evaluation was source-based in the same session, not an independent browser/device run. R7/R8 and R9 acceptance is bounded to its recorded evidence; hypothetical specimen approvals are not unfinished Skill stages. See [full limitations](docs/archive/ROADMAP-2026-10-09.md#acceptance-and-known-limits).

## Updating this roadmap

- Allowed package states are `Not started`, `In progress`, `Blocked`, `Completed` and `Reopened`. Keep at most one active package in the current workstream. Preserve closed ledgers separately. An unstarted prerequisite alone does not mark a package blocked.
- Update the package row, completed count, active/next package and authority together. Started work needs an execution-record link; completion needs dated acceptance evidence and satisfied prerequisites.
- Record the checked revision, actual checks, remaining limits and lead acceptance in the linked record. Keep local changes separate from integration/publication evidence.
- Retain useful completed evidence in tables/archives, not repeated execution prose. Archives are historical snapshots, never competing live trackers.
