"""Check that the full level of test-levels.toml matches the hosted test workflow.

The test reads the workflow file and the declaration. It compares the commands
after the known differences below. It uses the standard library only.

Known differences (workflow command -> full level command):

1. A workflow step with `working-directory: D` becomes `cd D && <command>`,
   because the driver runs each command alone with `bash -c`.
2. `python3 -m unittest discover` gets `-v` after `discover`. The ID
   comparison reads verbose unittest output.
3. `playwright install --with-deps chromium` becomes
   `playwright install chromium`. The option `--with-deps` needs `sudo`,
   which a local host does not give.
"""
import re
import tomllib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DECLARATION = ROOT / "test-levels.toml"


def workflow_commands(text):
    """Return the `run` commands of a workflow, in order, with the working directory applied.

    This reader handles the layout of the workflows of this repository: a step
    is a list item; `run:` has one line or a `|` block; `working-directory:`
    is a key of the same step.
    """
    commands = []
    steps = re.split(r"(?m)^\s*- (?=\w)", text)
    for step in steps:
        lines = step.splitlines()
        workdir = None
        run = []
        i = 0
        while i < len(lines):
            line = lines[i]
            m = re.match(r"^\s*working-directory:\s*(\S+)\s*$", line)
            if m:
                workdir = m.group(1)
            m = re.match(r"^(\s*)run:\s*(.*)$", line)
            if m:
                indent, rest = len(m.group(1)), m.group(2).strip()
                if rest in ("|", ">", "|-"):
                    i += 1
                    while i < len(lines):
                        body = lines[i]
                        if body.strip() and len(body) - len(body.lstrip()) <= indent:
                            i -= 1
                            break
                        if body.strip():
                            run.append(body.strip())
                        i += 1
                elif rest:
                    run.append(rest)
            i += 1
        for command in run:
            commands.append(f"cd {workdir} && {command}" if workdir else command)
    return commands


def apply_known_differences(commands):
    result = []
    for command in commands:
        command = command.replace("-m unittest discover ", "-m unittest discover -v ", 1)
        command = command.replace("playwright install --with-deps chromium", "playwright install chromium")
        result.append(command)
    return result


def compare(workflow, declared):
    """Return a list of differences. An empty list means the commands match."""
    expected = apply_known_differences(workflow)
    found = []
    for command in expected:
        if command not in declared:
            found.append(f"missing from the full level: {command}")
    for command in declared:
        if command not in expected:
            found.append(f"not in the workflow: {command}")
    if not found and expected != declared:
        found.append("same commands, different order")
    return found


class FullLevelParity(unittest.TestCase):
    def setUp(self):
        data = tomllib.loads(DECLARATION.read_text(encoding="utf-8"))
        self.assertEqual(data.get("schema_version"), 1)
        self.assertEqual(set(data["levels"]), {"full"})
        self.level = data["levels"]["full"]
        workflow = ROOT / self.level["ci_workflow"]
        self.workflow = workflow_commands(workflow.read_text(encoding="utf-8"))
        self.declared = list(self.level["commands"])

    def test_declared_keys(self):
        self.assertEqual(self.level["ids"], "unittest-verbose")
        self.assertGreaterEqual(self.level["timeout_minutes"], 10)
        self.assertEqual(self.level["ci_only"], [])
        self.assertTrue(self.workflow)

    def test_full_level_matches_workflow(self):
        self.assertEqual(compare(self.workflow, self.declared), [])

    def test_changed_command_is_found(self):
        changed = list(self.declared)
        changed[0] = changed[0] + " --extra"
        found = compare(self.workflow, changed)
        self.assertTrue(any("missing" in f for f in found), found)
        self.assertTrue(any("not in the workflow" in f for f in found), found)

    def test_new_workflow_command_is_found(self):
        found = compare(self.workflow + ["python3 scripts/new_check.py"], self.declared)
        self.assertEqual(found, ["missing from the full level: python3 scripts/new_check.py"])

    def test_removed_workflow_command_is_found(self):
        found = compare(self.workflow[:-1], self.declared)
        self.assertEqual(found, [f"not in the workflow: {self.declared[-1]}"])


if __name__ == "__main__":
    unittest.main()
