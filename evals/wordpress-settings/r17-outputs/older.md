Use **`wp.components.ComboboxControl`** for the recipient, subject to verification on your WordPress 6.8 settings screen. With 120 destinations, filtering makes finding one recipient practical. Keep a labeled `SelectControl` as the fallback if the combobox fails compatibility or accessibility checks.

### Recommended interface

- Use a single-column settings page with a clear heading, persistent **Recipient** label and concise explanation of what the recipient will receive.
- Show the current selection. Allow typing to filter existing destinations and require an explicit choice. Store the existing destination ID. Free text must never become a valid recipient.
- Place a primary **Save recipient** `Button` directly below the field and use a local `Notice` for persistent feedback.
- Reuse stable public `@wordpress/components` controls, WordPress typography and locally scoped spacing and color tokens. Keep the existing admin shell. No additional UI package, theme provider, command palette or page-level settings search is needed.

### What to verify

1. **Compatibility.** Confirm the public component exports, supported props, filtering behavior and matching `wp-components` styles on the actual 6.8 host. Declare `wp-components` and `wp-element` dependencies and load assets only on this screen. Exercise the fallback too.
2. **Selection.** Test all 120 options, duplicate labels, no matches, clearing, cancellation and a previously saved destination that becomes unavailable. Never silently substitute another recipient.
3. **Accessibility and layout.** Test keyboard navigation, Enter, Escape, Tab, visible focus and screen-reader announcements. Inspect the dropdown inside narrow `wp-admin`, at increased zoom and with long translated labels and supported RTL layouts.
4. **Saving.** Preserve existing storage and submission behavior. Recheck capabilities, nonce and allowed destination IDs server-side. Test rejected and duplicate submissions, preserve valid edits, reconcile lost responses before retrying and confirm the stored recipient after reload.

These are recommended acceptance checks. Runtime compatibility and rendered behavior remain unverified.
