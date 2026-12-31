# Test tiers and speed

Read this when a suite is too slow to run whole at every commit, or before accepting a change that makes it faster.

## Tiers

Give each tier a time budget, a place it runs, and a statement of what it leaves for the next one.

| Tier | Holds | Runs |
| --- | --- | --- |
| on-commit | Every protected contract, with a cheap witness | Affected tests in the commit hook. The whole tier at push and in CI |
| on-merge | Slow repeats of contracts that keep an on-commit witness | Affected tests at push. The whole tier in CI on pull requests and the main branch |
| expensive | Generated corpora and other end-to-end runs | The main branch only, and only when a changed path can reach it |
| live | Anything that calls a paid or outside service | On demand, never in CI. Block those calls in every other tier |

- Hold the on-commit tier to a budget people will wait for, about a minute for example. When it is over budget move the slowest repeat to a later tier. Never move the last witness of a contract.
- Select affected tests from static imports, followed through every module a test and the conftests above it reach. Run the whole tier when a conftest, the project metadata, the lockfile or the selector itself changes, and when the selection fails.
- Name what the selector cannot see. A changed template, prompt or data file imports nothing, so it selects nothing. State which command covers those files.
- Skip an expensive tier by listing the paths it cannot read, not the paths it can. An unknown path, an empty diff and an error in the comparison all run it. If a skipped run would have produced a profile that later jobs need, carry the last one forward with the hashes of the sources it measured.
- When an expensive tier finds a failure that a cheap test could have caught, add the cheap test. Example: a corpus run fails because one of its queries is over the server's cost limit. An on-commit test that only asks the server to admit every such query finds that without building a corpus.
- Put related findings in one comparison. `assert (failures, missing) == ({}, [])` shows both. Two assertions in a row hide the second until the first is fixed, which costs one more run of the slowest tier.
- Run the on-commit tier in random order in one CI job and print the seed. Keep other runs in their usual order, so a push does not fail over an ordering it did not cause.

## Trade a guarantee openly

Faster checks often come from weaker ones. Propose each weakening to the owner and wait for the decision. State what is lost, what code or time goes away, and what still catches the failure and when. Never add one as a side effect of a speed change. Record the accepted loss where the project keeps its decisions.

Example: "Move the page-count tests to merge. Lost: a layout regression reaches the branch and is found on the pull request. Gained: 20 s at every commit. Still on commit: the values a consumer reads from those pages."

## Coverage floors

- Set a floor for each distribution. One aggregate figure lets a small package fall behind unnoticed. Give generators and other test infrastructure a floor of their own.
- Require coverage of changed production lines as well, and fail when a changed file has changed statements and none was measured. Diff tools can report an unmeasured file as nothing to cover.
- Raise a figure with a test of a contract the uncovered lines carry, or by deleting a line nothing can reach. Do not use coverage pragmas or tests that only run lines.

## Measure a speed change

- Measure where the tier really runs, with CI's own settings: worker count, CPU and memory quota, and a temporary directory on the same kind of storage. A RAM-backed `/tmp` hides disk cost. More processes can win on a many-core workstation and lose under a CI quota.
- Alternate before and after, at least twice each. Record the machine's load beside every number. Discard a run that overlapped other heavy work, and say that it was discarded.
- Allow one measurer at a time on a shared machine. Two people timing at once measure each other.
- When the spread within one variant is larger than the difference between the variants, report no difference.
- Compare the tier's next CI step with the one before the change. Revert if it is slower, whatever the local numbers said.
- Treat a profile as advice on where to look. It never fails a build, and the profiled command keeps its own exit status.

## Scheduled deep runs

Run the tools that are too slow for any tier on a schedule, weekly for example: properties at a high example count, fuzzing, mutation testing, and a list of test lines that no tier executed.

- Start only if the main branch has a commit the last successful run did not see. A failed lookup runs the tools.
- Report only. Findings go to the job summary and an artifact. The job fails only when a tool could not run, so a red run always means broken tooling.
- Run one tool at a time, each with its own limit, and give the job a limit above their sum. On a limit interrupt the tool first so it prints what it has, then kill it.
- Keep the example database and fuzz corpora between runs.
- Treat the first run's failures as input to triage. Each one is a real defect, a wrong property or an accepted risk. A confirmed defect becomes an ordinary test in the tier its contract belongs to, since a random run may not find it again.
