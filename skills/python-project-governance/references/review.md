# Independent review

Use commit warnings and a required check across the complete PR or push. Two separate commits can change a rule and then rely on that change. Require owner review even for a pure policy removal. Introduce blocking enforcement after the initial test extraction and an advisory trial.

## Trusted classifier

Adapt [changes.py](../assets/governance/changes.py) in the protected base. Run it with isolated Python from a clean trusted checkout containing both Git objects. Fetch the contributor's commit as data. Never import or execute PR code in this job. Keep the workflow, required status, reviewers and exception policy under independent control. Run the proposed code and tests separately without privileged credentials.

```sh
python -I /trusted/governance/changes.py "$DIFF_BASE" "$HEAD_SHA"
```

- For a PR compute DIFF_BASE as the unique merge base of the trusted target tip and the exact proposed head. Use the current trusted target's classifier. A stale branch should not inherit unrelated target changes.
- For an existing branch push compare the event's before and after commits, including a force push. Fetch missing history. Treat a zero SHA, branch creation or deletion, missing objects and ambiguous merge bases as requiring explicit handling. Do not accept an empty comparison as a fallback.
- Git reports both paths of a move through delete and add with rename detection disabled. NUL separators preserve unusual filenames.
- Set IMPLEMENTATION_ROOTS and flat filenames for the project. Only allow neutral documents that no runtime or policy consumes. Protect every rule input, including shared fixtures, config, scripts, workflows, lockfiles, hooks and owner lists. Unknown paths require review. Check actual file types where a symlink could redirect a protected input.
- The sample protects whole shared config files. For frequent mixed edits split out policy files or compare independently parsed base and head tables. Count changes to both product and policy fields as mixed. Treat parse failures as errors. Inline suppressions in product code need a separate diff check or native lint rule. Path classification alone misses them.

| Exit | Required handling |
| --- | --- |
| 0 | Ordinary checks still required |
| 2 | Governance review required |
| 3 | Mixed change blocked pending explicit owner exception |
| Other | Infrastructure failure, stop |

Only the trusted controller may convert 2 or 3 to acceptance. Require the policy owner for authority, privacy, replay compatibility, eval integrity and enforcement changes. Bind approvals to the reviewed head and diff. Recheck after updates. A PR-authored label, commit message or environment variable cannot grant approval.

For a mechanical import move that cannot pass as two changes, record the invariant preserved and evidence from both versions. Keep changes to the enforcement engine separate when possible. An intentional policy expansion needs the owner's decision even if described as a stronger test. For time-limited waivers record scope, rationale, owner and expiry. Check the date on current PRs and scheduled audits with an injected clock for historical runs.

Test the classifier against pure implementation, pure policy, mixed commits, a renamed test, deletion, unfamiliar paths and missing history. The sample returns review decisions. Provider-side branch protection and approval checks need separate configuration.
