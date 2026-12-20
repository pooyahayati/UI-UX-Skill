## What the administrator should see

Keep the existing WordPress admin menu entry and page URL. Use a single column headed **Report settings**, followed by “Save each section separately.” Keep both sections visible without tabs, search or a sidebar.

### Weekly notifications

- **Send weekly notifications** — a `ToggleControl` showing the current setting.
- Help text — “Turn this on to send notifications once a week. Changes take effect when you save.”
- **Save notifications** — a `Button` directly below the toggle.

### Report name

- **Report name** — a `TextControl` with a persistent label above the current name. Explain any existing naming restrictions and what clearing the field means.
- **Save report name** — a separate `Button` directly below the field.

Use stable public `@wordpress/components` controls throughout, including `Notice` for persistent feedback. Follow the existing admin typography and colors. As a starting point, limit the text field to 560px, leave 24px between sections and allow everything to wrap on narrow screens.

## How saving should feel

Mark each edited section **Unsaved changes**. Show which section is saving and prevent duplicate submissions. Confirm only the values the server accepted, with messages such as “Weekly notifications saved.”

Saving one section must preserve the other section’s stored value and unsaved draft. An acknowledgement must also preserve edits made while saving.

Keep rejected input visible, associate the correction with its field and direct focus there when appropriate. If the response is lost, explain that the outcome is unknown and check the stored value before retrying. If initial loading fails, offer a retry and prevent saving assumed defaults.

## Acceptance checks

Run these in real `wp-admin` on WordPress 6.8 and 7.2 with PHP 8.3.

- Edit both sections, save one, verify the other draft survives, and independently inspect persisted values. Repeat in reverse. Test both notification states.
- Exercise invalid names, duplicate clicks, delayed responses, lost responses and failed loading.
- Verify existing capability checks, validation and storage behavior remain intact. Explain read-only access where supported.
- Complete both tasks by keyboard and screen reader. Check focus, announcements, contrast, zoom, wrapping and touch targets with the admin menu expanded and collapsed.
- Verify the no-build integration uses the host’s `wp-components` scripts and styles and `wp-element` on this page only. Check both versions for missing controls, unsupported properties, warnings and styling leaks into neighboring pages.

These are proposed acceptance checks. Runtime compatibility and rendered behavior remain unverified.
