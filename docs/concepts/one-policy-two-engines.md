# One Policy, Three Clients

## The Problem

Running several coding agents on one machine means a global instruction file, a skill directory,
and a set of hooks per client, and one more place for a rule to drift with every client added.
Claude Code and Codex can each lead a session. Antigravity can split work across a board.
I used to update whichever agent’s guide I had open. That’s how the rules about who commits,
which actions need permission and where to record decisions can quietly diverge.

## The Pattern

Write the operating policy once, in a client-neutral file. A client that supports imports (Claude
Code) imports it directly; a client that does not (Codex, Antigravity) gets it rendered into its
global guide as a managed block with a content hash. Adding a client is one more render target,
not one more policy. A check command fails when a rendered block does not match the source or
when the import is missing or duplicated. Skills follow the same rule: one tracked source
directory per skill, symlinked into each client's skill path, with a small per-client metadata
file where a client needs one. Everything else that is client-specific (keybindings, hooks,
slash-command wrappers) stays in that client's own directory and says so.

```text
agents/
├── shared/
│   ├── portable-policy.md        one source of truth
│   └── skills/<name>/            one source per skill, linked into every client
├── claude/   CLAUDE.md imports the policy; commands/, hooks/, settings
├── codex/    AGENTS.md carries a rendered, hash-marked managed block; prompts/, skills metadata
└── gemini/   GEMINI.md: the same managed block, plus the swarm client's lane rules
```

```text
<!-- BEGIN PORTABLE POLICY source=agents/shared/portable-policy.md sha256=<hash> -->
...rendered policy...
<!-- END PORTABLE POLICY -->
```

### Copies that cannot be rendered

One copy of the policy cannot be written by a script: a hosted chat client's custom instructions,
condensed by hand to fit its limit. It carries a stamp instead, a line naming the source file and
the first characters of its hash. `check` reads that stamp and fails when it names an old hash,
printing which copy is behind. Before the stamp check, the only thing that noticed a stale copy was
the change-briefing audit, which ran after the merge.

`render` does not fail on the stale copy, because rendering cannot fix it. An early version did,
and every policy edit made `render` exit with a false "still out of sync" after it had written
every guide correctly. The split is: `render` fails only on what it writes, `check` fails on
anything behind, and both name the copy that needs a human.

### A size meter on check

Every client loads its guide on every turn, and the policy is most of that guide. `check` prints,
per client, the bytes and characters that client loads each turn: its guide plus every import,
counted once. It warns above a budget (15,000 bytes for the Claude Code guide) but never fails on
size; drift still exits 1 and errors exit 2. The change is reported against a recorded baseline, and
only `check --record` moves that baseline. The first version saved a new reading on every check, and
since other tools call `check` automatically, "change since" came to mean "since the last automatic
call", which is nothing.

The meter landed eleven minutes before the cut it measured. In December the shared policy went from
11,991 to 6,926 bytes. Detail moved to files the policy links, each move leaving one line that says
when to read it. The git, authority, and authorization sections stayed word for word. A red-team
pass and a fresh reviewer then found limits that had moved behind a link, where an agent could break
them before it knew to look, and those went back inline.

### Same rules, different lanes

I can open a Codex session myself while telling Claude to call Codex only when I ask.
Those rules belong in the client guides. They can change independently of the shared rules
about authorship, permissions and continuity. See
[execution-path triage](execution-path-triage.md#the-engine-split).

## How To Apply It

Start with the policy sections that cause the most damage when they drift: authorship and git
authority, mutation gates, where decisions and handoffs are recorded, and how delegated work
carries authorization. [`templates/portable-policy.md`](../../templates/portable-policy.md) is a
working example. Keep it short enough to live in every session's context; move conditional
mechanics (how to debug the capture system, how to run a fleet) into skills that load on demand.

Give the render step a `check` mode and run it in the repo's test suite, so an edit to the source
that was not rendered, a hand edit to a rendered block, or a hand-kept copy with an old stamp, fails
loudly. Install skills by symlink from one tracked source, never by copying, so an improvement made
while working in one client is immediately live in the others.

Treat the hash check as ring one of a broader downstream audit whenever agent instructions, skills,
hooks, or model defaults change. Before closing a control-plane change, verify every ring that can
drift: rendered policy hashes across every active client (Claude Code, Codex, Gemini), skill
symlinks and registry entries, CLI links on `PATH`, client hook and effort configs, cross-repo
playbooks, the system changelog, and a recorded decision in the durable memory adapter. Audit and
prune unused global MCP servers and zero-use skills on a regular cadence so inactive tools stop
taxing every turn's startup context.

Keep a registry entry for each skill: owner or upstream, pinned provenance, what it can reach
(credentials, external writes, subprocesses), its trigger boundary with positive and negative
examples, validation evidence, last meaningful use, and status. An install is not validation.
[`templates/skill-registry.md`](../../templates/skill-registry.md) has the contract. When a skill
is vendored from someone else's repository, record the upstream commit, the licence, and every
local modification per file, so the next upstream pull is a diff and not an archaeology project.

## Failure Modes

A policy that is pasted rather than rendered is already two policies. A rendered block without a
hash is a paste with better manners. Skills copied into each client fork within a week. A policy
that grows to hold every rule becomes the prompt pile it replaced; conditional mechanics belong in
skills. A registry that records install dates but not uses carries dead prompt surface forever.
A size check that rewrites its own baseline on every run reports no growth, ever. A command that
fails on drift it cannot repair trains people to ignore its exit code.

Lane rules can drift too. When one client's guide says it owns a lane, the triage doc and the
other clients' guides should agree; a lane two clients both claim, or one nobody claims, is the
same failure as a stale hash.

## Related

- [`templates/portable-policy.md`](../../templates/portable-policy.md)
- [`templates/skill-registry.md`](../../templates/skill-registry.md)
- [Agentic operating system](agentic-operating-system.md)
- [Native swarms](native-swarms.md), the swarm client's lane
- [Kindred systems](../kindred-systems.md), for how vendored upstream skills are tracked
