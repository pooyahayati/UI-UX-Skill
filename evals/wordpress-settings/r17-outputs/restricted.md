**A copied link identifies a destination. It grants no access.** Anyone opening it should be evaluated against their own current permissions for the relevant site, regardless of who created the link.

### Search, commands and bookmarks

Use one server-authorized directory of destinations for all three entry points.

- **Local search** should match permitted labels, help text and aliases. Filter before matching and counting so restricted settings leave no clues in suggestions or result totals.
- **Host command palette** should register only permitted destinations and remove them when access changes. Preserve the host’s keyboard shortcut. Local search and bookmarks should remain usable if the palette is unavailable.
- **Bookmarks** should contain stable, non-sensitive destination identifiers. Keep credentials, entered values, search queries and drafts out of URLs.

### When someone opens a copied connection link

| Recipient | Expected behavior |
|---|---|
| Authorized plugin administrator | Open the relevant connection section and focus the requested field. Keep stored secrets masked. If a prerequisite prevents editing, focus its explanation. |
| Support staff | Show a neutral message such as “This destination is unavailable.” Offer a link to job status. Reveal no credential fields, configuration details or connection metadata. |
| Someone without plugin access | Enforce the host’s access-denied behavior without exposing plugin content. |

Unknown and removed destinations should receive the same neutral treatment as restricted destinations, without confirming whether a particular field exists.

### When access changes during a session

Recheck permissions on the server at entry and on every read, write and retry. Hiding controls alone cannot enforce access.

As soon as revocation is detected:

- Remove restricted search results, counts, commands and navigation entries.
- Close affected panels, clear sensitive drafts and cached details, and prevent late responses from restoring them.
- Block unauthorized saves and retries. If an earlier save has an uncertain outcome, avoid claiming success or automatically resubmitting it.
- Preserve independently authorized work. Someone retaining support access can continue inspecting non-sensitive job status, without credential management or job controls.
- Announce the change through a persistent, accessible notice and move focus to a safe destination if the previous control disappeared.

Apply the same checks to browser Back, Forward, refresh and restored sessions. Previously authorized content should never reappear while current access is being established.
