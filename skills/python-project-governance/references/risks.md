# Test menu

Use [recipes.py](../assets/governance/recipes.py) as a source of independent helpers. Copy the few that fit. Supply production adapters and independent failing examples. Run Python assertions with optimization off. Add a test only when its failure would change the decision to ship.

## Common development mistakes

| Risk | Smallest useful witness |
| --- | --- |
| Duplicate registration | Feed names to unique before building a dict. Register the same key twice and require rejection. |
| Config fallback | Use precedence for values where false, zero and empty text are valid overrides of a nonempty default. Exercise absence separately. |
| Shared mutable state | Use isolated against two fresh sessions. Mutating one must leave the other untouched. |
| Truncation | Feed limits producer and consumer bounds in the same units. Exercise encoded bytes or the schema column at the actual boundary. |
| Missing direct dependency | For each distribution map absolute imports to declared runtime packages. Account for stdlib, extras, namespaces and distribution aliases. A transitive install can conceal the error. |
| Layer leak | Use imports for simple absolute top-level bans. Exercise aliases. Use import-linter for relative, dotted and transitive dependencies. Dynamic loading needs a runtime check. |
| Broken release | Build a wheel from a clean checkout. Install only that wheel and its declared dependencies in a fresh environment. Run installed for ordinary modules and smoke-test entry points and packaged resources outside the checkout. Check namespace locations and distribution ownership separately. |
| Import side effects | Import with a temporary home, fake settings and denied network. Fail on unexpected writes, worker starts or credential lookups. Check imports separately from startup. |
| Hidden lint exemption | Introduce an unknown noqa, stale ignore, broad per-file exemption or excluded source root. Check native unused-suppression rules and review new waivers against base. |
| Expired exception | Use waiver with dates on either side of expiry. Link each exception to the rule and path it covers. |
| Broken docs | Rename a referenced specification. Check local paths and anchors with a Markdown-aware parser. Exclude generated output by explicit ownership. |
| Committed secrets | Run a dedicated scanner over the staged diff and complete branch range. Use synthetic detector fixtures. Filename checks alone cover only selected local artifacts. |
| Lost migration | Upgrade a small previous-release database with meaningful rows. Check data, indexes and constraints against intended behavior. Review edits to already applied migrations. |
| Lost cancellation | Cancel after acquiring a resource. A second operation must obtain it and observe consistent state. |
| Ambiguous schedule | Exercise both folds of a local repeated hour and a skipped hour using the project's stated policy. |
| Forgotten build input | Generate into a temporary tree and compare both file sets and bytes. Check new untracked outputs too. |

## Services and agents

These examples apply to projects with the corresponding decisions. Preserve the project's own authorization and persistence model.

| Risk | Smallest useful witness |
| --- | --- |
| Unauthorized operation | Use denied with a specific refusal and a recorder below dispatch. First prove the recorder observes an allowed action. Check queued effects and every independent entry path. |
| New privileged tool | Feed authority the effective actor registry and a reviewed per-actor ceiling. Include child agents, background jobs and rebuilt capability sets. Check required tools separately. |
| Draft becomes delivery | Exercise send-shaped requests through the public schema and provider adapter. Require refusal before credential access, queueing or transport. Test the allowed draft path with an inert recorder. |
| Confirmation drift | Change actor, destination or payload after approval. Refuse the changed operation and verify the original approval cannot be replayed. |
| Restart incompatibility | Feed compatible historical workflow, step and agent IDs and current registrations. Load a previous serialized record on each recovery worker. Review removals before changing the baseline. |
| Duplicate effect | Use replay with a crash injected after external success before checkpointing. Restart in a fresh process with the same persistent store and recording provider. Verify the crash point was reached. Only assert once-only effects if promised. |
| Nondeterministic replay | Replay with changed time and randomness and external I/O disabled. Compare durable call order and arguments. Check retry ownership at the client boundary. |
| Forged trusted record | Use fenced with a real trust parser and a recognized forged envelope. Exercise closing delimiters, newline folding and nested fields. Ensure useful untrusted content survives. |
| Logging disclosure | Use private on error rendering, traces and repr. Capture a real failure path with a public witness. Add format-specific transformations where relevant. |
| Storage bypass | Feed every ingress the same synthetic bytes and verify one approved storage path, witnessed provenance and no writes elsewhere. Exercise documented exceptions separately. |
| Invalid evaluation | An undeclared call must fail before a live adapter. Shared defaults cannot answer named-record reads or derive a return from observed output. Verify per-worker state isolation. |
| Misordered delivery | Force a terminal guard refusal and observe zero delivered text. Verify accepted text reaches the recorder. |
| Isolation drift | Compare permitted operations across supported platforms and test the effective denial in the deployed adapter. |

For a workflow rename, transport permission or comparable policy change, keep a failing example visible until its owner approves the new behavior. Never silently refresh the protected expectation from the proposed implementation.
