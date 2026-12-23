# bash-views

Counts how your Claude Code agents read files: with the Read tool, or with `cat`, `head` and
`sed -n` in Bash. A hook or log that matches only on Read never sees the second kind.

```sh
python3 -I bash_views.py              # the last 14 days of ~/.claude/projects
python3 -I bash_views.py --days 30 --min-calls 1
python3 -m unittest test_bash_views   # made-up transcripts, no real ones
```

It needs Python 3.9 or newer and nothing else. It makes no network calls, writes no files and prints
totals only: no command text, path, project name, session id or agent name.

The totals are also split by what Claude Code had told the model at the time. Some permission modes
send a paragraph saying `cat`, `head` and `sed -n` are fine. In others, the Bash tool's description
says to avoid them. Both are in the transcripts on recent builds.

The split isn't an experiment. Your tasks, models and permission modes move together.

It reads shell text with simple rules. It misses `cat $f` and `cat Makefile`, and any file a program
opens itself. I haven't finished checking its calls by hand, so read the shares as estimates.
