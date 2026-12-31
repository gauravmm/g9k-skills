# Many workers, one main branch

Read this when several agents or people change one repository at the same time and the full checks are too slow to run for each of them.

## Delay the merge to the main branch

1. Cut a dated integration branch, such as `dev-2030-01-31`, from the main branch.
2. Give each worker a clone and a branch of its own, cut from the integration branch. Workers in one tree run each other's half-finished edits, and a `git stash` or `checkout` by one changes the files of all.
3. The worker runs the cheap gates and merges its own branch: fetch, merge, push, and on a refused push fetch and merge again. Nobody force-pushes.
4. The coordinator merges the integration branch into the main branch from time to time, and runs the expensive gates once for each such merge instead of once for each worker.

The price is a later signal: an expensive failure appears after several changes have landed together, and someone must find which one caused it. Merge to the main branch more often when that search becomes costly.

- CI that skips the expensive jobs on the integration branch reports green without having run them. The coordinator runs them before merging to the main branch.
- Two branches that each pass can fail together. After a merge that was not a fast-forward, run the commit stage on the merged tree before pushing.
- Compare a branch with the point where it left the integration branch when selecting tests or judging changed lines. A comparison with the main branch charges each worker for everyone's changes.
- A change that needs the owner's decision stays on the worker's branch, pushed and unmerged, with the exact question in the hand-over. The rest of the work does not wait for it.

## Hand over evidence

Report the gate's stage, its exit status and the tree it ran on:

```sh
git rev-parse 'HEAD^{tree}'
```

A tree hash names the content, so the reader can check that what was tested is what was merged. "Hooks passed" is not evidence. Git does not clone hooks, a clean merge does not run the pre-commit hook, and `--no-verify` skips it. Add a commit-stage gate row that refuses a clone without the hook. It proves that the hook is installed, not that every commit ran it, so CI repeats the checks.

## Keep workers apart

- Give each worker a scratch directory of its own for scripts, logs and message files. In a shared one two workers choose the same file name, one overwrites the other's script, and a command reported as a gate run was something else.
- Check that the log of a gate run contains the gate's own output before reporting the result.
- Pass heavy commands through the shared wrapper in [containment](containment.md). Limits on each worker do not bound their sum.
- Stop processes by PID, and only your own. A pattern kill reaches other workers, and a wait loop on `pgrep -f` can match itself and never end.
- The coordinator checks at intervals for workers that stopped making progress: a wait that cannot end, an idle CPU under a job that claims to run, no new commit or file. It removes the check when the last worker is done.
