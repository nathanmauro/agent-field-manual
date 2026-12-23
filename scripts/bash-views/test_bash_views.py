"""Fixtures for bash_views.py. Every transcript here is made up.

python3 -m unittest test_bash_views
"""

import json
import os
import tempfile
import unittest

import bash_views as bv

AVOID = "IMPORTANT: Avoid using this tool to run `cat`, `head`, `tail`, `sed` commands"


def tool_call(call_id, name, **args):
    block = {"type": "tool_use", "id": call_id, "name": name, "input": args}
    message = {"model": "claude-test", "content": [block]}
    return {"type": "assistant", "cwd": "/work/demo", "message": message}


def bash(call_id, command):
    return tool_call(call_id, "Bash", command=command)


def read(call_id, path):
    return tool_call(call_id, "Read", file_path=path)


def reminder(on):
    return {"type": "attachment", "attachment": {"type": "auto_mode", "bashFirst": on}}


def snapshot(avoid):
    tools = [{"name": "Bash", "description": AVOID if avoid else "Runs a command."}]
    return {"type": "attachment", "attachment": {"type": "prompt_snapshot", "tools": tools}}


def request_shape(avoid):
    tools = [{"name": "Bash", "description": AVOID if avoid else "Runs a command."}]
    return {"type": "api-request-shape", "shape": {"tools": tools}}


class Commands(unittest.TestCase):
    def check(self, command, views, other_read=False, other_work=False):
        found = bv.analyze(command)
        self.assertEqual([path for _, path in found["views"]], views, command)
        self.assertEqual(found["other_read"], other_read, command)
        self.assertEqual(found["other_work"], other_work, command)

    def test_plain_views(self):
        self.check("cat app.py", ["app.py"])
        self.check("sed -n '10,40p' src/app.py", ["src/app.py"])
        self.check("cd /work && head -20 a.py", ["a.py"])
        self.check("cat a.py | head -50", ["a.py"])
        self.check("cat a.py; echo ---; tail -5 b.py", ["a.py", "b.py"])
        self.check("timeout 5 cat a.py 2>/dev/null", ["a.py"])

    def test_not_plain_views(self):
        self.check("cat a.json | jq .x", [], other_read=True, other_work=True)
        self.check("cat a.py > b.py", [], other_read=True, other_work=True)
        self.check("grep -n x a.py", [], other_read=True, other_work=True)
        self.check("sed -i s/a/b/ a.py", [], other_work=True)
        self.check("git show HEAD:a.py", [], other_read=True, other_work=True)
        self.check("ls -la", [], other_work=True)

    def test_heredoc_body_is_data(self):
        self.check("python3 - <<'EOF'\ncat a.py\nEOF", [], other_work=True)

    def test_a_view_beside_other_work(self):
        self.check("cat a.py && grep x b.py", ["a.py"], other_read=True, other_work=True)
        self.check("cat a.py && npm test", ["a.py"], other_work=True)

    def test_paths(self):
        self.assertEqual(bv.resolve("/work", ("sub",), "a.py"), "/work/sub/a.py")
        self.assertIsNone(bv.resolve("/work", (), "$F"))
        self.assertFalse(bv.is_literal([((), "$DIR/a.py")]))
        self.assertFalse(bv.is_literal([((), "/tmp/a.py")]))
        self.assertTrue(bv.is_literal([((), "/tmp/a.py"), ((), "b.py")]))


class Transcripts(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)

    def write(self, name, recs):
        path = os.path.join(self.folder.name, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as handle:
            handle.write('not json, "tool_use"\n')
            handle.writelines(json.dumps(rec) + "\n" for rec in recs)
        return path

    def test_counts_groups_and_files(self):
        main = self.write(
            "p/one.jsonl",
            [
                reminder(True),
                bash("1", "cat a.py"),
                snapshot(False),
                read("2", "/work/demo/b.py"),
                bash("3", "cat b.py && npm test"),
                reminder(False),
                request_shape(True),
                read("4", "/work/demo/c.py"),
                bash("5", "cat $DIR/f.py"),
            ],
        )
        self.write("p/one/subagents/agent-x.jsonl", [snapshot(False), bash("6", "cat d.py")])
        self.write("p/one/subagents/workflows/w/agent-y.jsonl", [read("7", "/work/demo/e.py")])

        result = bv.tally([main], 1)
        t = result["total"]

        self.assertEqual((t["calls"], t["read"], t["plain"]), (7, 3, 4))
        self.assertEqual((t["literal"], t["both"], t["nothing_else"]), (3, 3, 2))
        self.assertEqual((t["files"], t["files_read_saw"]), (5, 3))
        self.assertEqual((t["unresolved"], t["mentions"]), (1, 4))

        sizes = {label: c["calls"] for label, c in result["told"].items()}
        self.assertEqual(sizes, {bv.BASH_FIRST: 3, bv.READ_FIRST: 2, bv.NEITHER: 1, bv.UNKNOWN: 1})

    def test_a_forked_session_counts_each_call_once(self):
        shared = [bash("1", "cat a.py"), read("2", "/work/demo/b.py")]
        first = self.write("p/one.jsonl", shared)
        fork = self.write("p/two.jsonl", shared + [bash("3", "cat b.py")])

        result = bv.tally([first, fork], 1)
        t = result["total"]

        self.assertEqual((t["calls"], t["read"], t["plain"], t["copies"]), (3, 1, 2, 2))
        self.assertEqual((t["files"], t["files_read_saw"]), (3, 2))

    def test_small_sessions_are_left_out(self):
        path = self.write("p/one.jsonl", [bash("1", "cat a.py")])
        self.assertEqual(bv.tally([path], 2)["sessions"], 0)


if __name__ == "__main__":
    unittest.main()
