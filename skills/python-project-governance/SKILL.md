---
name: python-project-governance
description: Set up, audit or extend Python repository governance. Use during Python project scaffolding, when promoting existing invariants to protected tests, or when wiring a staged lint and test gate with independent policy review. Also use when making a gate or suite faster, bounding or sandboxing gate runs, freezing existing violations, or merging many agents' branches. Ordinary feature tests alone do not need this skill.
---

# Python project governance

Protect decisions a feature change should need separate authority to reverse. Ask which existing test should still reject the change after the developer updates all the feature tests.

## Choose the contracts

1. Read project instructions, tooling, deployment boundaries and recent regressions. List current enforcement before proposing more.
2. Promote existing witnesses first. Keep member fixtures in scope. Extract only the relevant cases from mixed files. Preserve assertions, parametrization, setup and teardown. Compare old and new collected cases and results, including the ordinary full suite. Record any changed coverage.
3. Keep one test per distinct failure. Permit direct registration checks, configuration relationships and independent layers where a silent violation matters. Use independent expected values. A generated snapshot derived from today's implementation cannot approve itself.
4. Route formatting and API bans to Ruff, types to the existing checker, dependency direction to import-linter and local syntax rules to the project's pattern linter. Use tests for runtime behavior and cross-file contracts. Test input constraints at their runtime owner.
5. Choose from [the risk menu](references/risks.md) and [executable recipes](assets/governance/recipes.py). Trim aggressively. Give each retained policy a failure example, a positive control, a reason, an owner and its first mandatory stage. Use a temporary mutation to prove the real gate rejects the violation.
6. Run mandatory cases independently of affected-test filters, network services and live credentials. Keep the full suite inclusive. Use fake transports with no ability to send. Preserve explicit human approval requirements in the target project.

## Read further when it applies

| Situation | Reference |
| --- | --- |
| The suite is too slow, a speed change needs measuring, or deep test tools need a schedule | [Test tiers and speed](references/tiers.md) |
| A step can hang, exhaust the machine, or needs a sandbox | [Limits, quotas and sandboxes](references/containment.md) |
| Several agents or people merge into one repository | [Parallel work](references/parallel-work.md) |
| Existing code breaks a new limit, a mistake suggests a gate, or a dependency bump changes output | [Ratchets and new gates](references/ratchets.md) |
| A change edits the rules themselves | [Independent review](references/review.md) |

Never weaken a guarantee to gain speed or remove code without asking. Tell the owner what is lost and what goes away, then wait for the decision.

## Install the smallest useful gate

Use Git and Python 3.10+ for these templates. Run the syntax check on the project's minimum supported interpreter where possible. Adapt for older floors. Merge into existing tooling and avoid overwriting local policy.

- Copy [gate.py](assets/governance/gate.py), [checks.py](assets/governance/checks.py) and [locations.py](assets/governance/locations.py) into the project's root governance directory. Use the project's virtual environment. Keep the standalone self-check for small projects.
- Edit the catalog in gate.py. Every row has a stable ID, earliest stage, rule, rationale and argument vector. Keep the runner read-only in CI. Add native checks already in use, avoiding duplicate runs in hooks. Use a project-owned catalog even when the skill is installed globally.
- The four defaults detect case or Unicode path collisions, selected local artifacts, duplicate Python test definitions and invalid Python. Adapt file scope for vendored code and intentional invalid fixtures. These checks use tracked paths. They reject unstaged Python changes for content checks. Run through pre-commit's staged view or a clean CI checkout.
- For pytest projects follow [pytest integration](references/pytest.md). For change control follow [independent review](references/review.md). Keep review classification in a trusted job outside the PR's gate.
- Run the commands below. Connect commit to an always-running local hook with pass_filenames false. Use push for slower offline checks. Require the full ci stage on a clean checkout. Measure runtime before setting a budget. Give every row and CI step that can hang a time limit. Keep fixing formatters local.
- Document the gate command, scope, exception authority and test placement in project instructions. Report what was wired, what remains advisory, and which provider settings need an owner.

```sh
python governance/gate.py --list
python governance/gate.py --check discovery
python governance/gate.py --stage commit
python governance/gate.py --stage push
python governance/gate.py --stage ci
```

Stages accumulate. A selection is diagnostic only. Examples to insert in the catalog when applicable follow.

```python
Check("format", "commit", "Ruff formatting", "Keep formatting diffs mechanical", ("ruff", "format", "--check", ".")),
Check("lint", "commit", "Ruff rules", "Catch ignored errors before review", ("ruff", "check", "--no-fix", ".")),
Check("complexity", "commit", "Cap branch complexity", "Keep decisions reviewable", ("ruff", "check", "--isolated", "--select=C901", "--ignore-noqa", "--config", "lint.mccabe.max-complexity=15", "src")),
Check("dead-code", "commit", "Check unused code", "Catch unreachable paths and unused arguments", ("vulture", "src", "--min-confidence", "80")),
Check("types", "commit", "Type contracts", "Catch incompatible callers", ("pyright",)),
Check("lock", "commit", "Lock matches metadata", "Avoid implicit re-resolution", ("uv", "lock", "--check")),
Check("layers", "push", "Dependency contracts", "Keep optional services isolated", ("lint-imports",)),
Check("self", "push", "Run self-check", "Verify the public entry point", (sys.executable, "test_app.py")),
Check("suite", "push", "Full pytest suite", "Exercise integration paths", (sys.executable, "-m", "pytest")),
```

Adapt the source roots and thresholds before enabling these examples. Pin tools in the development environment. If a required test needs an external binary, provision it for local and CI runs. Fail when it is missing. Exercise a wrong result to verify the tool reads the fixture.

- Measure the C901 distribution with the same command and a limit of zero. Choose a cap after inspecting the outliers. Preserve transaction boundaries, durable call order and error precedence during extraction. If a staged rollout needs temporary allowances, freeze each function at its measured score in a [table that may only fall](references/ratchets.md). Test at the cap and one above it.
- Inspect lower-confidence Vulture findings separately for unused functions. Verify callbacks, console scripts, public APIs and test-only references before blocking or deleting a candidate. A shared name can hide a dead function. Add a uniquely named orphan to check what the selected threshold actually catches.

Run [scripts/verify.py](scripts/verify.py) from the skill with a Python interpreter containing pytest when changing the templates. It creates disposable Git history and checks passing and failing runs. Repeat representative mutations in the actual project after installation.

Run `PYTHONPATH=assets python scripts/recipe_examples.py` from the skill directory for passing and failing examples of the adapter contracts. The recovery example tests the helper with a recorder. The application test must inject the actual crash and restart.
