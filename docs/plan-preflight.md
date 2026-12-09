# Plan preflight

The plan preflight checks the structure of a plan before an agent runs it.
The checker is `scripts/plan_preflight.py`. It is a pinned copy from the template.
Do not edit it by hand.

## Check one plan

Run this command from the repository root:

```sh
python3 scripts/plan_preflight.py plans/<plan>
```

Replace `<plan>` with the name of the plan folder.
Exit code 0 means the plan is valid.
Any other exit code means the plan has an error. Read the message, fix the plan and run the command again.

## Check all plans

```sh
python3 scripts/plan_preflight.py --all
```

CI runs this command in the `context` workflow
(`.github/workflows/context.yml`). A failing plan fails the CI run.
