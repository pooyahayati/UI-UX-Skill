**Review the existing English, left-to-right light sample first.** Keep one responsive proposal and refine it before starting dark mode or localization.

### Next design step

Use a representative analytical workflow to evaluate the redesign. For example, can an analyst identify a change, compare periods, isolate the affected segment, inspect underlying records and return without losing their filters?

Make the comparison baseline, units, date range, active filters and data freshness visible. Distinguish missing or delayed data from genuine zero values. Preserve existing metric definitions, permissions and workflows.

### Recommended tools

| Purpose | Recommendation |
|---|---|
| Frontend | Keep React and Tailwind CSS. |
| Components | Use **shadcn/ui** as the default foundation, subject to project compatibility. Adopt only the components needed. |
| Charts | Use **Recharts** through the shadcn/ui chart components. Choose line charts for trends and bars for category comparisons. |
| Data tables | Use TanStack Table with shadcn/ui when advanced filtering, sorting or column management is needed. |
| Theming | Share semantic CSS variables across components and charts, with dedicated light and dark values. |
| Validation | Use an interactive React preview, Playwright, axe-core and manual keyboard and visual inspection. |

Apply the product’s established typography, palette, spacing and density. The component kit leaves the visual direction open.

### Review order

1. **English LTR light — pending.** Inspect the same proposal at narrow, intermediate and wide widths. Review filtering, drill-down, keyboard focus, chart labels, accessible exact-value alternatives, loading, empty, stale, partial and error recovery states. Gather feedback, revise and obtain explicit approval for that revision.
2. **English LTR dark — required.** Derive it from the approved light revision. Preserve layout, typography and workflows. Review contrast, chart series, gridlines, tooltips, selection and focus states. Obtain separate approval.
3. **Secondary language — undecided.** After dark approval, confirm whether another language is required and obtain authorization for its scope. If approved, review actual translated content, direction, formatting and responsive behavior. Preserve chronological and quantitative chart meaning.
4. **Rollout.** Record decisions, sample revisions, feedback, evidence and approvals in `DESIGN.md`. Obtain separate authorization before implementation.

No implementation or rendered validation has been performed. The immediate decision remains approval or correction of the English light sample.
