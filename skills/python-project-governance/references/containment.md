# Time limits, quotas and sandboxes

Read this when a gate or CI step can hang, exhaust a machine, or run code that should not reach the repository or the network.

## Put a limit on every step that can wait

A step without a limit fails by never finishing, which looks the same as slow work.

- Set a timeout on each CI job, download, package-manager lock, container health check, remote call and lock wait. `curl` needs `--connect-timeout` and a stall limit (`--speed-limit` with `--speed-time`) or `--max-time`. A loop that polls a service needs a deadline.
- Put a hard cap on an agent's measurement loop, in runs and in minutes, before it starts.
- Kill the whole process group on a timeout. Killing only the parent leaves grandchildren running and holding the output pipe. In Python start the child with `start_new_session=True` and call `os.killpg`.
- Let the inner limit expire before the outer one, so the failure names the step and not the job.
- Give a child `/dev/null` as standard input unless it needs input. In `while read -r item; do tool "$item"; done < list` the tool can read the rest of the list, and the loop then ends early with success. A script passed on standard input (`ssh host bash -s`) has the same fault: a command in it can consume the lines that follow.

## Bound a parser of untrusted input

Parse in a child process, so that a hang, a crash in a native library or a huge allocation becomes one refused document.

- The parent holds the wall clock. The child sets `RLIMIT_AS` for memory, `RLIMIT_CPU` a little above the wall limit so that it stops even if the parent was killed, and `RLIMIT_CORE` 0.
- Measure the slowest and largest real inputs, one child each, and set each limit to a stated multiple of that maximum. Example: 2.1 s and 189 MiB at most give 30 s and 1 GiB. Write the measurement beside the limit.
- Start Python with `-I`, so neither the working directory nor `PYTHONPATH` supplies a module. Discard the child's stderr if messages can quote a private document.
- Test the time limit, the memory limit and a crash. In each case the parent must carry on.

## Reproduce CI's quota and protect the host

A transient systemd scope applies a cgroup limit to a command and all its children, without root:

```sh
systemd-run --user --scope --quiet --collect -p CPUQuota=800% -p MemoryMax=16G -p MemorySwapMax=0 -- uv run pytest
```

- Set the worker count yourself. `nproc` and `os.cpu_count()` still report every core of the machine under a CPU quota, so an automatic count starts too many workers. A count slightly below the quota leaves room for the parent process.
- Give every self-hosted runner of a pool the same quota. Otherwise a job's time depends on which runner took it, and one job can starve another.
- On a workstation pass heavy commands through one wrapper that takes a machine-wide lock (`flock`), checks available memory, waits up to a limit, and exits with a distinct status when there is no room. Put them in one slice, so that the cap covers their sum. Log each start, wait and exit.
- Page cache counts toward a cgroup's memory. Set `MemoryMax` from a measured run and not from process sizes alone.

## Let the resource refuse the write

A check that must not write should be unable to. Open a SQLite store with `mode=ro` (`sqlite3.connect("file:store.db?mode=ro", uri=True)`). A write then raises, and a missing file is an error instead of a new empty store. Use `PRAGMA query_only = ON` for one phase of a connection that writes at other times, and a read-only transaction on PostgreSQL. Checks that share a read-only store also save a copy each, and one that starts to write fails at once instead of disturbing its neighbours.

## Option: bubblewrap

This is an option to consider, not a part of the templates. The limits above bound time and memory. They do not stop code from writing to the repository or using the network. [Bubblewrap](https://github.com/containers/bubblewrap) (`bwrap`) does that without root or an image, which suits generated tests, a contributor's code or a fuzz target:

```sh
bwrap --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --bind "$SCRATCH" "$SCRATCH" \
  --unshare-all --die-with-parent --new-session --chdir "$PWD" \
  .venv/bin/python -m pytest -p no:cacheprovider
```

- `--ro-bind / /` leaves the whole filesystem readable, credentials included. For code you do not trust bind only the interpreter, the libraries and the checkout, and pass `--clearenv` with the few variables it needs.
- `--unshare-all` includes the network. Install dependencies before entering. `--share-net` restores the network.
- `--new-session` stops the sandboxed process from typing into the calling terminal. `--die-with-parent` leaves nothing behind when the gate is killed.
- Arguments are applied in order: put a writable bind after the read-only one it overlays, and one under `/tmp` after `--tmpfs /tmp`.
- It needs unprivileged user namespaces, which some hosts restrict. Test it on the CI runner, and fail when it cannot start. Never fall back to an unsandboxed run.
- The arguments decide how strong the sandbox is, and every bound socket is a way out. It sets no memory or CPU limit, so combine it with a systemd scope.
- Prove it with a test that tries to write to the checkout and to open a connection, and requires both to fail.
