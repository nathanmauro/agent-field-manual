#!/usr/bin/env python3
"""How do your Claude Code agents read files: with the Read tool, or with Bash?

Reads Claude Code's own transcripts under ~/.claude/projects, main sessions and subagents, and
counts Read calls against Bash calls that print a file (`cat f`, `head -20 f`, `sed -n 1,40p f`).
It splits the counts by what Claude Code told the model about reading files at the time.

Standard library only. Nothing is written and nothing leaves your machine. It prints totals only:
no command text, path, project name, session id or agent name.

  python3 bash_views.py                       the last 14 days
  python3 bash_views.py --days 30 --min-calls 1
  python3 bash_views.py --root DIR            another transcripts folder

What counts as a plain view: a `cat`, `head`, `tail`, `less`, `nl`, `bat` or `sed -n` that names a
file, whose text goes to the model with at most a trim after it. `cat f | grep x` is not one.

It reads shell text with rules, not a shell parser, so treat every share as an estimate. It misses a
file named by a bare variable or with no slash or extension (`cat $f`, `cat Makefile`), and a file
that a program opens itself.
"""

import argparse
import glob
import json
import os
import re
import shlex
import statistics
import time
from collections import Counter

VIEW_VERBS = {"cat", "head", "tail", "less", "nl", "bat"}

# Stages after a view that only trim or lay out its text. Anything else filters or computes.
TRIM_VERBS = {"head", "tail", "cut", "sed", "nl", "cat", "column", "fold", "less", "expand", "fmt"}

READ_VERBS = VIEW_VERBS | {
    *("sed", "awk", "grep", "rg", "egrep", "wc", "jq", "diff", "cut", "sort", "uniq", "file"),
    *("stat", "md5", "shasum", "xxd", "strings", "yq", "plutil", "sqlite3", "column", "tr"),
    *("cmp", "find"),
}
GIT_READS = {"show", "diff", "log", "blame", "cat-file", "grep"}

WRAPPERS = {"cd", "env", "time", "timeout", "command", "sudo", "exec"}
SILENT = {"", "cd", "echo", "printf", "true"}
OUT_OPERATORS = {">", ">>", "1>", "1>>", ">|", "&>", "&>>"}

FILE_LIKE = re.compile(r"(^[~/.]|/|\.[A-Za-z0-9]{1,6}$)")
STATEMENT_END = re.compile(r"\|\||&&|;|\n")
HEREDOC = re.compile(r"<<-?\s*['\"]?(\w+)['\"]?")
TEMP_PATH = re.compile(
    r"^(/tmp/|/private/tmp/|/var/folders/|/private/var/folders/|/dev/)|scratchpad"
)

AVOID_LINE = "Avoid using this tool to run"

BASH_FIRST = "told that cat, head and sed -n are fine (Bash-first reminder)"
READ_FIRST = "told to avoid cat, head and sed (Bash tool description)"
BOTH = "told both"
NEITHER = "told neither"
UNKNOWN = "not recorded"


# --- Reading one Bash command ---------------------------------------------------------------


def split_words(stage):
    try:
        return shlex.split(stage, comments=True)
    except ValueError:
        return stage.split()


def command_words(stage):
    """A stage's words after assignments and wrappers such as `env` or `timeout 5`."""
    words = split_words(stage)

    while words and "=" in words[0] and not words[0].startswith("-"):
        words = words[1:]

    while words and words[0] in WRAPPERS:
        if words[0] == "cd":
            return []
        words = words[1:]
        if words and re.fullmatch(r"\d+[smh]?", words[0]):
            words = words[1:]

    return words


def verb_of(words):
    return os.path.basename(words[0]) if words else ""


def without_heredocs(command):
    """The command with heredoc bodies dropped: they are data, not commands."""
    lines = []
    marker = None

    for line in command.splitlines():
        if marker:
            if line.strip() == marker:
                marker = None
            continue
        found = HEREDOC.search(line)
        if found:
            marker = found.group(1)
        lines.append(line)

    return "\n".join(lines)


def reads_a_file(words):
    """True when the stage names a file and its verb reads one, or it reads git history."""
    verb = verb_of(words)

    if verb == "sed" and any(word.startswith("-i") for word in words[1:]):
        return False

    if verb in READ_VERBS:
        args = [word for word in words[1:] if not word.startswith("-")]
        return any(FILE_LIKE.search(arg) for arg in args)

    if verb == "git" and len(words) > 1:
        if not words[1].startswith("-"):
            return words[1] in GIT_READS
        return len(words) > 3 and words[3] in GIT_READS

    return False


def is_view(words):
    verb = verb_of(words)

    if verb == "sed":
        return any(re.fullmatch(r"-[A-Za-z]*n[A-Za-z]*", word) for word in words[1:])

    return verb in VIEW_VERBS


def file_arguments(words):
    """The files a stage reads, and whether its output goes into a file."""
    paths = []
    to_file = False
    index = 1

    while index < len(words):
        word = words[index]
        index += 1

        if word in OUT_OPERATORS:
            target = words[index] if index < len(words) else ""
            index += 1
            to_file = to_file or target != "/dev/null"
            continue

        if word in ("2>", "2>>"):
            index += 1
            continue

        attached = re.match(r"^(?:1|&)?>>?\|?(.+)$", word)
        if attached:
            to_file = to_file or attached.group(1) not in ("/dev/null", "&1", "&2")
            continue

        if word == "<" or word.startswith(("-", "2>", "<<")):
            continue

        if FILE_LIKE.search(word):
            paths.append(word)

    return paths, to_file


def plain_view_paths(words, later):
    """The files a view stage prints, or [] when its text is filtered, copied or not there."""
    paths, to_file = file_arguments(words)

    if to_file or any(file_arguments(stage)[1] for stage in later):
        return []

    if any(verb_of(stage) not in TRIM_VERBS for stage in later):
        return []

    return paths


def analyze(command):
    """What the tally needs to know about one Bash command.

    views       (directories an earlier `cd` named, file) for each file plainly viewed
    stages      how many plain-view stages the command holds
    other_read  it also reads files some other way: a search, git history, a filtered view
    other_work  it also does something that is not a view, a `cd` or an `echo`
    """
    found = {"views": [], "stages": 0, "other_read": False, "other_work": False}
    moved = ()

    for statement in STATEMENT_END.split(without_heredocs(command)):
        stages = [stage.strip() for stage in statement.split("|") if stage.strip()]
        parsed = [command_words(stage) for stage in stages]
        after_view = False

        for index, words in enumerate(parsed):
            raw = split_words(stages[index])
            if len(raw) >= 2 and raw[0] == "cd":
                moved += (raw[1],)

            paths = []
            if reads_a_file(words):
                if is_view(words):
                    paths = plain_view_paths(words, parsed[index + 1 :])
                found["other_read"] |= not paths

            if paths:
                found["views"] += [(moved, path) for path in paths]
                found["stages"] += 1
                after_view = True
            elif not after_view and verb_of(words) not in SILENT:
                found["other_work"] = True

    return found


def is_literal(views):
    """True when no name holds a shell variable and at least one points outside temp folders."""
    names = [path.strip("\"'") for _, path in views]

    if any("$" in name for name in names):
        return False

    return not all(TEMP_PATH.search(name) for name in names)


def tidy(path):
    if not path or not path.startswith("/"):
        return None

    return os.path.realpath(path)


def resolve(cwd, moved, name):
    """The absolute path of a file a command names, or None when the text cannot tell."""
    base = cwd or ""

    for step in moved + (name,):
        step = step.strip("\"'")
        if not step or re.search(r"[$`*?{}\[\]]", step):
            return None
        base = os.path.join(base, os.path.expanduser(step))

    return tidy(base)


# --- Reading one transcript -----------------------------------------------------------------


def avoid_line_in(rec):
    """Whether this record's copy of the Bash tool description says to avoid `cat`, or None.

    Two record types can hold it: `prompt_snapshot` attachments, and `api-request-shape` on
    newer builds.
    """
    attachment = rec.get("attachment")
    if isinstance(attachment, dict) and attachment.get("type") == "prompt_snapshot":
        tools = attachment.get("tools")
    elif rec.get("type") == "api-request-shape":
        tools = (rec.get("shape") or {}).get("tools")
    else:
        return None

    for tool in tools or []:
        if isinstance(tool, dict) and tool.get("name") == "Bash":
            return AVOID_LINE in json.dumps(tool)

    return None


def events(path):
    """The records of a transcript the tally uses, in order."""
    marks = ('"tool_use"', '"auto_mode"', '"prompt_snapshot"', '"api-request-shape"')

    with open(path, errors="replace") as handle:
        for line in handle:
            if any(mark in line for mark in marks):
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(rec, dict):
                    yield rec


def told(reminder, avoid):
    if avoid is None:
        return BASH_FIRST + ", description not recorded" if reminder else UNKNOWN

    if reminder:
        return BOTH if avoid else BASH_FIRST

    return READ_FIRST if avoid else NEITHER


def calls(path):
    """Yield one dict per tool call, labelled with what the harness had told the model.

    The reminder in force is the last one recorded above the call. The tool description is
    recorded after the first reply on some builds, so the first copy also covers calls above it.
    """
    recs = list(events(path))
    reminder = False
    avoid = next((seen for seen in map(avoid_line_in, recs) if seen is not None), None)

    for rec in recs:
        seen = avoid_line_in(rec)
        if seen is not None:
            avoid = seen
            continue

        attachment = rec.get("attachment")
        if isinstance(attachment, dict) and attachment.get("type") == "auto_mode":
            reminder = bool(attachment.get("bashFirst"))
            continue

        if rec.get("type") != "assistant":
            continue

        message = rec.get("message") or {}
        for block in message.get("content") or []:
            if isinstance(block, dict) and block.get("type") == "tool_use":
                yield {
                    "id": block.get("id"),
                    "name": block.get("name"),
                    "input": block.get("input") or {},
                    "model": message.get("model") or "unknown",
                    "cwd": rec.get("cwd") or "",
                    "told": told(reminder, avoid),
                    "reminder": reminder,
                }


def session_files(main):
    """A session's transcripts: the main one, its subagents and the agents a workflow started."""
    folder = main[: -len(".jsonl")] + "/subagents"

    return [
        main,
        *sorted(glob.glob(folder + "/agent-*.jsonl")),
        *sorted(glob.glob(folder + "/workflows/*/agent-*.jsonl")),
    ]


def measure(call):
    """The counters one call adds to, and the files it viewed."""
    if call["name"] == "Read":
        return ["calls", "read"], []

    if call["name"] != "Bash":
        return ["calls"], []

    found = analyze(call["input"].get("command") or "")
    views = found["views"]
    adds = ["calls", "bash"]

    if not views:
        return adds, []

    adds.append("plain")
    if not found["other_read"]:
        adds.append("no_other_read")
    if is_literal(views):
        adds.append("literal")
        if not found["other_read"]:
            adds.append("both")
            if not found["other_work"]:
                adds.append("nothing_else")

    return adds, views


def tally_session(main, seen):
    """Count one session. `seen` holds call ids already counted in this run.

    A forked or resumed session starts as a copy of the records it grew from, so one call can
    sit in several files. It counts once, in the file read first. What a copied call read is
    still remembered, so a later view is not taken for the first sight of that file.
    """
    total = Counter()
    by_told = {}
    by_model = {}
    viewed = set()
    read = set()
    read_before = set()

    for path in session_files(main):
        for call in calls(path):
            is_read = call["name"] == "Read"
            target = tidy(call["input"].get("file_path")) if is_read else None

            if call["id"] in seen:
                total["copies"] += 1
                if is_read:
                    read_before.add(target)
                continue

            seen.add(call["id"])
            adds, views = measure(call)
            total.update(adds)
            by_told.setdefault(call["told"], Counter()).update(adds)
            by_model.setdefault(call["model"], Counter()).update(adds)

            if is_read:
                read.add(target)

            for moved, name in views:
                full = resolve(call["cwd"], moved, name)
                total["mentions"] += 1
                total["unresolved"] += full is None
                viewed.add(full)

    outside = {file for file in viewed if file and not TEMP_PATH.search(file)}
    read_outside = {file for file in read if file and not TEMP_PATH.search(file)}
    either = outside | read_outside
    total["files"] = len(either)
    total["files_read_saw"] = len(either & (read | read_before))

    return total, by_told, by_model


# --- The whole run --------------------------------------------------------------------------


def oldest_first(paths):
    """So that a call copied into a later session counts in the one it ran in."""

    def born(path):
        stat = os.stat(path)
        return getattr(stat, "st_birthtime", stat.st_mtime), path

    return sorted(paths, key=born)


def find_sessions(root, days):
    cut = time.time() - days * 86400
    return [
        path
        for path in glob.glob(os.path.join(root, "*", "*.jsonl"))
        if os.path.getmtime(path) >= cut
    ]


def tally(paths, min_calls):
    result = {"sessions": 0, "total": Counter(), "told": {}, "model": {}, "shares": []}
    seen = set()

    for path in oldest_first(paths):
        total, by_told, by_model = tally_session(path, seen)
        result["total"]["copies"] += total.pop("copies", 0)

        if total["calls"] < min_calls:
            continue

        result["sessions"] += 1
        result["total"].update(total)

        for name, groups in (("told", by_told), ("model", by_model)):
            for label, counts in groups.items():
                result[name].setdefault(label, Counter()).update(counts)
                result[name][label]["sessions"] += 1

        if total["read"] + total["plain"] >= 10:
            result["shares"].append(total["plain"] / (total["read"] + total["plain"]))

    return result


def share(part, whole):
    return f"{part / whole:.0%}" if whole else "n/a"


def against(counts, key):
    return f"{counts[key]:>7}  {share(counts[key], counts[key] + counts['read']):>4}"


def print_groups(title, groups):
    print()
    print(title)
    print("  sessions    calls     Read    plain Bash    strictest Bash")

    for label, c in sorted(groups.items(), key=lambda item: -item[1]["calls"]):
        print(
            f"  {c['sessions']:>8}  {c['calls']:>7}  {c['read']:>7} {against(c, 'plain')}"
            f"     {against(c, 'nothing_else')}   {label}"
        )


def report(result):
    t = result["total"]
    print(f"sessions: {result['sessions']}, tool calls: {t['calls']}")
    print(f"copies of a call already counted, skipped: {t['copies']}")
    print(f"Bash calls: {t['bash']} ({share(t['bash'], t['calls'])}), Read calls: {t['read']}")
    print()
    print("Bash calls that view a file, and their share against the Read calls")

    for key, label in (
        ("plain", "hold at least one plain view"),
        ("no_other_read", "hold one, and read no file any other way"),
        ("literal", "hold one, and name a literal path outside temp"),
        ("both", "both limits at once"),
        ("nothing_else", "strictest: both limits, and the call does nothing else"),
    ):
        print(f"  {against(t, key)}  {label}")

    print()
    print(f"distinct files viewed either way, outside temp, per session: {t['files']}")
    print(
        f"  a log that watches only the Read tool saw {t['files_read_saw']} "
        f"({share(t['files_read_saw'], t['files'])})"
    )
    print(f"  paths in views that could not be resolved: {t['unresolved']} of {t['mentions']}")

    if len(result["shares"]) >= 2:
        q1, median, q3 = statistics.quantiles(result["shares"], n=4, method="inclusive")
        print(
            f"per session, plain-view share through Bash, quartiles: "
            f"{q1:.0%} / {median:.0%} / {q3:.0%} over {len(result['shares'])} sessions"
        )

    print_groups("by what Claude Code had told the model", result["told"])
    print_groups("by model", result["model"])


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--root", default=os.path.expanduser("~/.claude/projects"))
    parser.add_argument("--days", type=float, default=14)
    parser.add_argument("--min-calls", type=int, default=20, help="skip smaller sessions")
    args = parser.parse_args()

    paths = find_sessions(args.root, args.days)
    result = tally(paths, args.min_calls)

    if not result["sessions"]:
        print("no sessions found; try --days, --min-calls or --root")
        return

    report(result)


if __name__ == "__main__":
    main()
