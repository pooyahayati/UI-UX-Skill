## Design note — Finding and revisiting failed synchronizations

**Keep the existing native WordPress table** in the plugin’s operations area. Give each job a stable, bookmarkable detail page. The operator should be able to find a failure across the entire collection, inspect it, and return later even if the job’s status changes.

### Find a failure

Show the site or collection scope and last successful refresh above the filters. Provide a **Failed** filter, a separate **Partially completed** option, and search by job ID or other supported identifiers.

Apply filtering, search and sorting at the data source before pagination. Show the current range and total matching count when available. If selection already exists, distinguish **Select this page** from selecting all matching records.

Each row should show the job ID, affected records or destination, status in words, last update and a named link such as **View job 4821**. Keep identity, status and the link visible at narrow widths.

### Inspect and return

Lead with what failed, what succeeded, what remains affected and the safest next step. For example, “94 of 100 records synchronized. Six failed because the destination rejected their IDs.” Show affected records when authorized. Keep redacted technical diagnostics in an expandable section.

**Back to results** and browser Back should restore filters, search, sort, page, selected IDs, scroll position and keyboard focus to the originating link. If the job disappeared or no longer matches, explain the change and focus a neighboring row or the list heading. Recheck access on every visit before showing details or restoring results.

### Show reliable status

- Distinguish accepted, scheduled, queued, running, waiting or retrying, partially completed, completed, failed and cancelled. Show percentages only when measurable.
- Keep configuration, authorization, last successful service check and job progress separate. Refresh the job’s confirmed state on return.
- Distinguish an empty collection, no matches, unavailable data, stale results and denied access. Preserve authorized last-known results with a timestamp during refresh failures. Clear restricted data on access loss.
- Keep failure guidance visible and announce meaningful updates without moving focus. Offer **Retry** only with backend support, permission and duplicate protection.

### Tools

Reuse native table markup, controls and paging. Consider `DataViews` from `@wordpress/dataviews` only if richer views justify it, after checking the WordPress entry point, dependencies and styles on minimum and current supported hosts. Keep the native fallback. `DataForm` serves structured editing and adds no value here.

Host compatibility, keyboard return, narrow-screen behavior and large-query performance remain unverified.
