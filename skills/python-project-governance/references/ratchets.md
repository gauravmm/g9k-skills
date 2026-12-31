# Ratchets and new gates

Read this when adding a limit that existing code already breaks, or when deciding whether a mistake deserves a gate.

## Freeze what exists and let it only fall

A new limit often finds old violations. Fixing them all first delays the rule, and a general exemption makes it useless. Freeze each violation at its measured value in a tracked table and enforce the limit everywhere else.

- A value above its entry fails, and so does a violation without an entry.
- A value below its entry also fails until the lower number is written. Otherwise the slack lets the code grow back. An entry that is within the limit or whose subject is gone must be removed.
- Lowering or removing an entry needs nobody's permission. Adding or raising one needs the owner. A tool that rewrites the table refuses to raise an entry without an explicit flag.
- Compare exactly and keep the table sorted, so that its diff shows the decision.

| Measure | Freeze per | Note |
| --- | --- | --- |
| Cyclomatic complexity | function | Measure with inline suppressions ignored |
| Docstring length | docstring | A long one hides the few facts the code does not show |
| Duplicated lines | file | Counts survive edits that would change a clone's identity. One clone can still replace another within a file's count |
| Statements of the rule scripts that no protected test executes | file | A gate nobody tests can stop refusing without notice |
| Calls of a costly pure function in a fixed scenario | function and scenario | Also count repeats of the same input. Call counts do not vary with load as timings do |

A frozen table also shows what a limit costs. State the limits of each measure in its catalog row: a lower duplicate count can mean that two copies drifted apart, not that they were shared.

The inventory of mandatory tests works differently. It must equal the collected set, so an addition fails as well as a removal. See [pytest integration](pytest.md).

## Turn a mistake into a gate

When someone makes a mistake that code could have caught, propose the check together with the fix. Add it if the mistake is plausible again, the check is cheap and its false alarms are rare. Rules that came about this way:

| Mistake | Gate |
| --- | --- |
| A test passes locally but was never committed | Refuse an untracked file that pytest would collect. pre-commit sets unstaged edits aside and leaves untracked files in place |
| A test runs git in a temporary repository from inside a hook and changes the real one | Drop the variables `git rev-parse --local-env-vars` lists from the environment of every test run. A hook exports `GIT_INDEX_FILE`, and from a linked worktree `GIT_DIR`, and both override the working directory. Keep them for checks that read the index being committed |
| A property test is made fast by lowering its example count | Refuse a count below the profile's unless a slower tier runs the same property in full |
| A file is cut to zero bytes and still imports | Refuse an empty Python file other than `__init__.py` |
| A prompt or another input changes but results keep their old revision | Require the revision to rise above its value at the merge base |
| An inline suppression lifts a security ban | Run the ban with suppressions ignored, and take exemptions only from the root configuration |
| Documentation names a file that was renamed | Resolve links and paths in tracked markdown |

Give the check a violating and a passing example, and run it on the present tree before proposing it. A check with many exceptions on its first day is a wrong rule or needs a ratchet.

## Dependency bumps

A bump that changes rendered or extracted output can still be accepted. Regenerate and inspect the affected expectations. Say in the hand-over which outputs changed. If model or extraction quality was measured on the old output, tell the owner that a new evaluation cycle is needed, since the old scores no longer describe the system.
