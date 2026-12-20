**Investigate the false success message first.** Administrators may leave the page believing a change is active while the plugin continues using the previous settings.

### 1. High severity — failed saves reported as successful

**Evidence and confidence.** Administrators reported this behavior. Confidence is medium because the failure has not been reproduced and its cause is unknown.

**Recommended correction.** Trace the existing PHP submission from validation through storage to the notice. Show success only for changes the server confirms. On rejection, keep a visible page-local error, identify any invalid fields, explain how to recover and retain safe edits. If the response is lost, say the save could not be confirmed and check stored values before retrying.

**Acceptance check.** Exercise a successful save, invalid input, a denied write and a storage failure. Compare each notice with the values actually stored after reload. Confirm that failed saves never produce a success notice and that users can correct errors without re-entering valid fields.

### 2. Medium severity — disabled destination gives no next step

**Evidence and confidence.** The supplied description identifies the missing explanation. Confidence is medium. The reason for disabling the destination remains unknown.

**Recommended correction.** Verify the controlling condition. Place a short, persistent explanation beside the destination naming the prerequisite or who can change it. Link to the prerequisite when accessible. If a link takes users to the disabled destination, move focus to its explanation. Keep existing access restrictions intact.

**Acceptance check.** Verify that keyboard and screen-reader users can discover the reason and next step. Check that saving another field leaves the disabled destination’s stored value intact. Raise this finding to high severity if it blocks a required task with no recovery path.

### Scope and limits

Keep the three-field PHP form, existing save boundaries, validation, permissions and storage. The absence of build tooling is no defect. If a redesign is later authorized, assess stable public `@wordpress/components` controls against the supported WordPress versions. Neither finding requires a migration.

This audit covers the supplied description only. I did not inspect source code, render the page in `wp-admin`, test permissions or persistence, or perform accessibility and narrow-screen checks. No files were changed.
