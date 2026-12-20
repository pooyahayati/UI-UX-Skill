### Search and navigation

Place a labeled **Search settings** field above one level of task-based navigation. Use the stable WordPress `SearchControl` and show keyboard-accessible results with their section names.

Both “where reports get sent back” and “callback” should lead to the same destination, for example **Report delivery → Callback URL**. Index visible labels, safe help text and curated synonyms such as “webhook.” Exclude stored values, secrets and internal option names.

Announce result counts without moving focus while typing. Let users choose between ambiguous matches. Escape dismisses results and returns focus to search. Clearing the query restores normal navigation.

Selecting a result opens its section, expands any collapsed group and focuses the field. If delivery is off and the address is unavailable, focus the explanation instead.

> Report delivery is off. Turn it on to edit the callback URL.

Provide a link to the delivery toggle. Preserve the existing address and leave activation to the user.

### Shortcuts

Keep search and direct links available throughout WordPress 6.8–7.2. Where the host already provides a compatible command palette, offer frequent destinations such as **Open report callback settings**. Preserve WordPress’s keyboard shortcut. Close the palette before moving focus to the destination.

Search, commands and direct links should share one list of permitted destinations. Filter before counting results, recheck access on entry and save, and remove inaccessible destinations when permissions change. Links should contain only stable destination identifiers.

### Validation

Show expected formats beside fields. Explain errors inline and provide a persistent, linked summary for multiple errors. If validation returns after the user changes sections, make the affected section visible and provide a direct route to the invalid field. Keep all other drafts intact.

### Saving and recovery

Place **Save report delivery** directly below its controls where delivery can be saved independently. Preserve existing save boundaries and mark each modified section **Unsaved**.

- Searching, switching sections and using Back or Forward preserve drafts, errors and pending saves. Warn before leaving if work could be lost.
- Show **Saving…** and prevent duplicate submissions. Confirm only the submitted values, keeping newer edits marked unsaved.
- On rejection, preserve input and explain how to correct it.
- If the response is lost, show **Save status unknown** and check stored values before retrying.

A confirmed settings save establishes what was stored. Delivery success requires separate evidence.

Verify the proposed experience in the actual WordPress 6.8 and 7.2 admin screens, including keyboard navigation, narrow layouts, restricted access and interrupted saves.
