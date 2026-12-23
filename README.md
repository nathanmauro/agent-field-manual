![Magnetic tape threads through an exploded reel-to-reel recorder](docs/assets/transport.webp)

# Agent Field Manual

I’m [Nathan Mauro](https://nathanmauro.io). I use Claude Code, Codex and Antigravity to build
software. Here’s how I split up a job, check the result and pick it back up the next day.
I’ve included the tools, the failures and a few habits I dropped after measuring them.

[Run an example](#one-reply-two-sessions) · [Copy my setup](#start-with-one-repo) ·
[Browse the manual](docs/guide.md) · [Session tools](docs/guide.md#session-tools) ·
[Current stack](#current-stack)

## One reply, two sessions

I can answer an agent from my phone. Say it asks what format I want for an export.
I type **“Use CSV.”** Before I tap Send, a new session takes over the same terminal tab.

Should it get my answer?

If it picked up the export and the original question is still open, yes. If I’ve started
something else in that tab, no. A review caught my code using a list of tabs that could be
ten seconds old. Even a fresh list left a gap between checking the session and typing into it.

Run this from the repo with Node.js 20 or newer. It makes no network calls.

```sh
node examples/reply-race/replay.js
```

The replay runs six cases. In the last one, you get to see something I can’t see from my phone.
The terminal got the message. The sender has no idea. A second attempt with the same ID writes
nothing.

[How I fixed the race](docs/workflows/reply-to-a-session.md) ·
[Read the code](examples/reply-race/replay.js) · [Inspect the tests](examples/reply-race/replay.test.js)

I use [Herd](https://github.com/nathanmauro/herd) to find a live terminal and check which
session owns it before sending. [Rex App](https://github.com/nathanmauro/rex-app) lets me
reach Rex and Herdr sessions from another device. The replay runs without either tool.

## Notes from my desk

**I turned off automatic recall.** I tried feeding past decisions into each prompt. In one
evaluation, 7 of the 54 snippets were useful. Now I ask [Black Box](https://github.com/nathanmauro/black-box)
a specific question when I pick up a project. [Read the memory study](docs/concepts/handoffs-and-continuity.md).

**Zooming in cost me a receiver.** In a lacrosse game I’m building,
one agent changed the opening shot on phones. I wanted the player with the ball big enough to
see and both wings still in play. [Here’s the comparison, including the test that stayed red](docs/workflows/camera-review.md).

**My agents read a lot of files with `cat`.** Over 14 days, 74% of the calls that showed a file went
through Bash. That's my loosest count. If I only take Bash calls that do nothing but print files
outside temp folders, it's 35%. A log that watches only the Read tool saw 28% of the distinct files
I could trace.
[Run the count on your own transcripts](scripts/bash-views/).

**I talk to a room full of terminals.** One session listens, finds the tab that owns the work
and relays my words. The first version tried to do the work itself. I used it on three days.
[Listen in on eight turns](docs/voice-bosun.md#a-real-exchange) or
[read the dispatcher’s instructions](templates/bosun-brain/CLAUDE.md).

## Start with one repo

I start by writing down what an agent may change, how I’ll check it and what the next session
needs if I walk away. These two files work without any of my services.

```sh
git clone https://github.com/nathanmauro/agent-field-manual.git
cd agent-field-manual
cat templates/AGENTS.md templates/HANDOFF.md
```

Take the parts that fit your project. In [AGENTS.md](templates/AGENTS.md), name a real command
that proves the change works. In [the handoff](templates/HANDOFF.md), write the last thing you
verified and the first thing you’d do next. [Here’s a filled-in example](examples/durable-handoff/handoff.md).

When a second agent joins, give each writer a separate checkout. Hand the reviewer the diff
and the acceptance criteria. Have the coordinator try the result before it commits.
[See the workflow](skills/isolated-workflow/SKILL.md).

A fix agent finishing is not the same as the fixed diff passing review. This runs the real
workflow template against scripted agents, offline, and shows where the two differ:

```sh
node examples/isolated-build/replay.js
```

```text
Case                               agents fixApplied status           verified
Reviewers find nothing             3      false      verified         true
Fix lands, re-check is clean       6      true       verified         true
Fix reports done, issue remains    6      true       needs-attention  false
```

[Read why the template re-checks once and stops](examples/isolated-build/).

## Current stack

Reviewed December 12, 2026. These are my local choices. The templates leave the models up to you.

| Job                         | What I use                                                                                                  |
| --------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Run a session               | Claude Code with Opus 5.5, or Codex with GPT-6.3 Astra. Either can lead.                                    |
| Split up a broad search     | Gemini 4 Neon in Antigravity, with a shared task board.                                                     |
| Get a second opinion        | Mythos 5.2 for a single question with no tools, or a separate reviewer for a diff.                          |
| Work away from the keyboard | A private phone view of the desk, Herdr for visible sessions and Bosun for voice.                           |
| Pick up where I left off    | Git for changes, Black Box for decisions and handoffs, Linear for dated tasks and plans that span sessions. |

For a visual tour, [Salvo](https://github.com/nathanmauro/salvo) turns projects into planets
and sends superseded sessions into a black hole. Its demo uses fictional sessions.

I keep the [shared rules](templates/portable-policy.md) in one place. The
[manual index](docs/guide.md) covers the tools, diagrams, examples and retired experiments.
The [public boundary](docs/private-public-boundary.md) explains what stays on my machine.

[Changes](CHANGELOG.md) · [Audit](.github/workflows/audit.yml) · [MIT license](LICENSE)
