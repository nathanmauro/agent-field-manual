# Changelog

All notable changes to this repo are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Entries are dated by commit date.
Entries before 2026-10-31 were backfilled from the git history. On 2026-11-01 the history was
squashed into a single sanitized root commit, so this file is now the change record.

## 2026-12-24

- [Context budget](docs/concepts/context-budget.md) ranked a whole memory server as the second-worst
  single tool. It was one tool on that server.

## 2026-12-23

- Fixed what the 12-22 pass missed. [Context budget](docs/concepts/context-budget.md) and the
  [context guard](docs/concepts/context-guard.md) summary say the rotating guard is retired,
  [tools](tools/README.md) claims 22% of MCP tokens instead of 38%,
  [voice and Bosun](docs/voice-bosun.md) gives the first design three days of use throughout, and
  [native swarms](docs/concepts/native-swarms.md) no longer lists the deleted supervised channel.
- Removed the link to Agent Signals, which is private.
- Added [bash-views](scripts/bash-views/), a one-file count of how Claude Code agents read files:
  the Read tool against `cat`, `head` and `sed -n` in Bash. Its tests use made-up transcripts and
  run in the public audit.

## 2026-12-22

- Corrected eleven claims that didn't match their source, in
  [context budget](docs/concepts/context-budget.md),
  [one policy across clients](docs/concepts/one-policy-two-engines.md),
  [context guard](docs/concepts/context-guard.md),
  [execution-path triage](docs/concepts/execution-path-triage.md),
  [kindred systems](docs/kindred-systems.md) and [voice and Bosun](docs/voice-bosun.md). The context
  guard page now says the rotating version was retired on 2026-12-14.
- Removed the links to Agent Observatory.

## 2026-12-14

- Deleted the cross-vendor channel I no longer use: `skills/codex-workflow-hybrid`,
  `skills/claude-remote`, `scripts/codex-runner` and its test,
  `docs/concepts/supervised-delegation.md`, `examples/supervised-delegation/`, and the
  `codex-from-claude` and `claude-from-codex` workflow pages. Pointers to them are gone; the
  archived lean build, which needed the runner, says it no longer runs as written.

- The [isolated workflow](skills/isolated-workflow/SKILL.md) re-checks the final diff once after
  a fix and reports `status` and `verified`. An [offline replay](examples/isolated-build/) runs
  the real template against scripted agents, and its tests joined the public audit.
- Ported the December streamline: a shorter [shared policy](templates/portable-policy.md) whose
  detail lives behind links, a stamp check and size meter for
  [one policy across clients](docs/concepts/one-policy-two-engines.md), the shelf for skills with
  almost no use ([registry](templates/skill-registry.md),
  [kindred systems](docs/kindred-systems.md)), and the reversal on the cross-vendor worker bus in
  [execution-path triage](docs/concepts/execution-path-triage.md).

## 2026-12-12

- Mapped the [session tools](docs/guide.md#session-tools) to the questions they answer and
  linked the [reply example](docs/workflows/reply-to-a-session.md#try-the-terminal-check)
  to Herd’s session check.
- Rebuilt the [cover](README.md) around an actual reply race. The [index](docs/guide.md)
  keeps the recipes, templates and retired experiments together.
- Added a [six-case replay](examples/reply-race/) and offline tests to the public audit.
  The [write-up](docs/workflows/reply-to-a-session.md) separates a confirmed turn from a lost
  receipt and describes what happens if the terminal changes hands during a send.
- Added [a camera review](docs/workflows/camera-review.md) and the
  [recall and ticket audits](docs/concepts/handoffs-and-continuity.md). Updated the stack,
  voice handoff, policy, project guide, skill examples and delegation notes.
- Added an original series of tape recorder illustrations made with ImageGen. The cover
  follows a strip of tape through an exploded recorder. The memory chapter follows a courier
  across a wave of tape. The voice chapter puts the desk above a city at night.

## 2026-12-07

- Revised the voice chapter’s introduction and title for the story edition.

## 2026-11-23

The repo is renamed from `agentic-workflows` to `agent-field-manual`, the one consolidated public
home for how I work with agents; GitHub redirects the old name. It also gains a context-budget
section, consolidated here instead of a separate repo. Tool output across 18,873
transcripts was measured first: MCP connectors were 3.6% of tool-result tokens, Bash 48% and Read
35%. The section ships what came out of that.

### Added

- [`docs/concepts/context-budget.md`](docs/concepts/context-budget.md): the measurement, the
  three fixes, and what is still unknown.
- [`tools/`](tools/README.md): five read-only CLIs (`gmail-thread`, `gcal-agenda`,
  `gdrive-find`, `gdrive-read`, `linear-find`) on one shared contract, plus `mcp-inventory`,
  which ranks MCP tools by tokens against a map of their lean replacements. Offline tests.
- [`hooks/mcp-result-guard/`](hooks/mcp-result-guard/README.md): a Claude Code hook that forces
  Gmail plain text when the format is unset and trims MCP results over 20K characters, saving
  the full copy. Fails open. Tests run in the public audit.
- [`scripts/tool-stats/`](scripts/tool-stats/): a transcript scanner and a local page showing
  what every tool call costs in tokens.
- [`docs/concepts/context-guard.md`](docs/concepts/context-guard.md): design notes for rotating
  sessions at a clean break instead of autocompacting.

## 2026-11-21

The stack moves from two engines to a 2+1 split: Claude as primary builder and orchestrator with
a stateless specialist oracle, Gemini in Antigravity as primary for native swarms and
cross-repo operations, and Codex as an opt-in cross-vendor verifier. Also a sanitized drift sync
for worktree placement and isolated same-vendor delegation defaults.

The retirement review ran early on usage data: the multi-project fleet, the leanest cross-vendor
build skill, and the spray launcher are archived as reference (zero real uses since the engine
went opt-in); the worker bus and the council seat stay. The skill-registry template gains a
`retired` example row.

### Added

- [`skills/isolated-workflow/`](skills/isolated-workflow/SKILL.md): the default delegated build
  as a public skill and workflow template. A fresh-context implementer, separate-context
  functional and editorial reviewers, a fix pass for real issues only, a quoted authorization
  block, and a main loop that owns git. The template is syntax-checked by the public audit.
- [`docs/concepts/native-swarms.md`](docs/concepts/native-swarms.md): board-coordinated swarms
  compared with shell-supervised worker buses, the lane each engine owns, the hand-back rule for
  deep single-repo builds, and the isolation rule that editing workers never share a checkout.

### Changed

- [`README.md`](README.md): new subtitle and badge, and a rewritten current-stack block for the
  2+1 engine split, isolated builds by default, native swarms, open-work broadcasts, and the
  2026-11-30 retirement review. The workflow picker, pattern list, and field-manual table link
  the new skill and concept. Last reviewed 2026-11-21.
- [`docs/concepts/one-policy-two-engines.md`](docs/concepts/one-policy-two-engines.md): retitled
  "One Policy, Three Clients". One rendered policy now reaches three clients, and lane rules
  (what each client owns and when it hands off) live outside the managed block. The filename is
  kept so existing links resolve; link text across the docs follows the new title.
- [`docs/concepts/execution-path-triage.md`](docs/concepts/execution-path-triage.md): a
  native-swarm engine row, an engine-split table set from usage data, an isolated-build and a
  fan-out row in Reach For / Not, and a dated retirement watch list for the tools that mainly
  drove the cross-vendor engine.
- [`templates/portable-policy.md`](templates/portable-policy.md): an open-tentacles rule. Started
  but unfinished work gets a broadcast through the memory adapter's notice primitive (kinds
  `tentacle`, `hazard`, `invariant`) with a follow-up time, and a periodic sweep collects stale
  ones.
- [`docs/diagrams.md`](docs/diagrams.md): the operating-system diagram shows the swarm client
  handing deep builds back to the builder.

- [`templates/portable-policy.md`](templates/portable-policy.md): add the shadow-tree worktree
  location rule (keep the main projects directory 1:1 with real repositories, place agent/feature
  worktrees under a dedicated shadow tree such as `$HOME/worktrees/<project>/<slug>`, and remove
  clean or merged worktrees when finished).
- [`docs/concepts/execution-path-triage.md`](docs/concepts/execution-path-triage.md) and
  `skills/codex-workflow-hybrid/SKILL.md`: record that
  isolated same-vendor delegation (fresh implementer, separate verifier contexts, optional
  stateless adversarial oracle) is now the default delegated build path, with cross-vendor Codex
  delegation over a supervised channel as an explicit opt-in.

## 2026-11-13

Sanitized drift sync across fleet effort defaults, council runner isolation, supervised-delegation
transports, and skill-registry templates.

### Changed

- [`skills/codex-fleet/launch.sh`](skills/codex-fleet/launch.sh),
  [`skills/codex-fleet/SKILL.md`](skills/codex-fleet/SKILL.md),
  `docs/workflows/codex-from-claude.md`, and
  `scripts/codex-runner`: default `CODEX_EFFORT` for unattended fleet
  rounds is now `high` on the standard service tier (matching `recon-workflow.js`), overridable per
  run; `codex-runner` notes that interactive `herdr-core` (`herdr-app` + `hc`) implements the same
  four-verb supervision contract over rollout JSONL.
- [`skills/council/SKILL.md`](skills/council/SKILL.md) and
  [`docs/concepts/council-review.md`](docs/concepts/council-review.md): document child-process
  isolation (temporary run directory as `cwd` and scrubbed parent-session `CLAUDECODE`,
  `CLAUDE_CODE_*`, and `CODEX_*` variables except `CODEX_HOME`) and environment-overridable model
  and effort knobs.
- [`docs/kindred-systems.md`](docs/kindred-systems.md) and
  [`templates/skill-registry.md`](templates/skill-registry.md): record how locally authored shared
  skills coexist beside vendored upstream copies, and add compact inventory and model-pin hygiene
  sections to the skill registry template.

## 2026-11-12

Voice ops chapter: the dispatcher brain pattern from daily voice use, with numbers and a real
transcript.

### Added

- [`docs/voice-bosun.md`](docs/voice-bosun.md): an open-mic voice call into one Claude Code
  session that is told to do no project work, reads every session on the desk, relays spoken
  words into the session that owns the work, and spawns tabs for new work. Includes 17 days of
  call and turn numbers counted from the event log, what failed, a sanitized eight-turn
  transcript, what leaves the machine, a threat model, and a `desk` verb table for Herdr and tmux.
  The voice front end is a swappable part; the metered OpenAI Realtime API is the supported way to
  copy it.
- [`templates/bosun-brain/`](templates/bosun-brain/CLAUDE.md): the brain's project guide and its
  voice rules, generalized from the private originals. Only the read verbs and `desk away` are
  allowlisted; sends need the owner to name the session and the words or a yes, and changes to
  shared state need the owner's words.

### Changed

- [`scripts/prose-placeholders.py`](scripts/prose-placeholders.py) skips
  `<!-- site:... -->` pull markers, so a doc can mark the summary a site build reads. Any other
  HTML comment is still reported, and a placeholder beside a marker still fails.
- [`README.md`](README.md) links the chapter from "Pick your workflow", "See one run", and the
  copyable foundations, and the footer links the author site, nathanmauro.io.

## 2026-11-10

November stack refresh: stateless specialist routing, `herdr-core` session placement, read-only
`explore` mode, queue backpressure, and zero-model handoff summary reuse.

### Added

- Stateless specialist oracle stage and engine path in
  [`docs/concepts/execution-path-triage.md`](docs/concepts/execution-path-triage.md),
  [`docs/workflows/codex-led-session.md`](docs/workflows/codex-led-session.md), and
  [`docs/diagrams.md`](docs/diagrams.md): strip tool/MCP schemas and session boilerplate when
  querying a 2x-cost deep-reasoning specialist for physics/math derivations, mechanism design, or
  adversarial red-teaming.
- `explore` work mode, an anti-rabbit-hole gate for mid-task tangents, queue backpressure caps for
  unattended background pipelines, and out-of-band learning capture in
  [`templates/portable-policy.md`](templates/portable-policy.md) and
  [`docs/concepts/execution-path-triage.md`](docs/concepts/execution-path-triage.md).
- Multi-ring downstream drift verification and MCP/skill startup pruning guidance in
  [`docs/concepts/one-policy-two-engines.md`](docs/concepts/one-policy-two-engines.md).
- Read-to-write handoff discipline and zero-model summary reuse (reusing a standing closeout
  handoff directly as the session summary in Black Box) in
  [`docs/concepts/handoffs-and-continuity.md`](docs/concepts/handoffs-and-continuity.md).

### Changed

- [`README.md`](README.md) stack block updated for November 2026: interactive session drivers at
  `medium` effort by default, dedicated fast/standard tiers for delegated and fleet builds, the
  2x-cost specialist isolated behind a stateless zero-tool oracle CLI rather than used as a
  multi-turn bash driver, and Gemini included under the shared rendered policy.
- `skills/claude-remote/SKILL.md` and
  `docs/workflows/claude-from-codex.md` migrated from the
  retired single-binary `herdr` subcommands to `herdr-app` (`tab.new` / `space.new`) plus `hc`
  (`herdr-core` `get` / `read` / `send` / `run --bg`).
- `skills/claude-remote/scripts/start-claude-remote`
  accepts `--effort` / `CLAUDE_EFFORT` (defaulting to `medium` instead of hardcoded `max`).

## 2026-11-01

A full audit of the October refresh, every finding adversarially verified before it was fixed.

### Changed

- Hero plate retitled to the two-engine thesis ("Claude Code + Codex / one team, one policy"),
  with a Claude ⇄ Codex strand on the delegate-to-verify step and every label collision cleared.
  The README alt text now describes the plate.
- Diagram gallery aligned with the contracts it draws: the supervised sequence only verifies and
  commits on exit 0, the operating-system diagram shows both engines and the shared policy, the
  fleet diagram shows the three modes and the fail-closed merge, and the authorization record
  shows all five fields.
- The codex-fleet launcher passes its sandbox explicitly (`workspace-write` plus the repo's git
  dir, the run dir, and network) instead of inheriting it from the user's Codex config.
- The public audit fails closed: a crashing placeholder check, a missing required local
  denylist, and invalid SVG assets now fail it. Private names moved out of the tracked script
  into the gitignored local denylist; CI checks generic shapes (home paths, personal email,
  token prefixes, private link shapes).
- The hybrid and lean workflow templates and the council skill carry the authorization record.

### Fixed

- codex-runner: `watch` no longer reports a turn that finished during the scan as gone; `stop`
  takes the record lock for the whole stop; read-only polls no longer block `send`; `start`
  claims agent names atomically.
- codex-fleet: `FULL_AUTO` refuses to merge a slice stacked on a non-default branch; a refused
  `gh pr merge` no longer holds the fleet in REVIEW; symlinked installs resolve to the right
  directory; the health probe reports real outcomes and stops the whole verify command on
  timeout; zero-round fleets are refused; local-only slices stack and hand off correctly.
- claude-remote: a failed `--settings-extra` merge stops the launch instead of dropping hooks;
  `--dry-run` works without tmux or claude installed; the prompt follows `--`.
- council: the run command no longer depends on an unset `$PACK`.
- Docs: a broken sentence in codex-from-claude, commit/push rules in codex-led-session matching
  the portable policy, kindred-systems no longer claiming vendored skills live here, a recall
  verb in the adapter template, and the durable-handoff example matching its template.

## 2026-10-31

The repo was last refreshed on 2026-08-19. This pass brings it back in line with the system as
it runs in October 2026, with Codex as a first-class engine beside Claude Code.

### Added

- README rewritten in the owner's voice as a dated portfolio: a "Current stack (as of October
  2026)" block, "What it demonstrates" with links to evidence, and "See one run".
- Supervised delegation contract
  (`docs/concepts/supervised-delegation.md`) and the
  public reference adapter `scripts/codex-runner` with an offline test
  (`scripts/tests/test-codex-runner.sh`).
- A recorded supervised turn, including its failure, in
  `examples/supervised-delegation/`.
- One policy, two engines
  ([`docs/concepts/one-policy-two-engines.md`](docs/concepts/one-policy-two-engines.md)) with the
  portable policy template ([`templates/portable-policy.md`](templates/portable-policy.md)).
- Authorization provenance
  ([`docs/concepts/authorization-provenance.md`](docs/concepts/authorization-provenance.md)) and an
  "Authorization Carried" section in [`templates/HANDOFF.md`](templates/HANDOFF.md).
- Execution-path triage
  ([`docs/concepts/execution-path-triage.md`](docs/concepts/execution-path-triage.md)): stage,
  then engine, before anything heavy runs.
- Skill registry template ([`templates/skill-registry.md`](templates/skill-registry.md)).
- Codex-led session workflow
  ([`docs/workflows/codex-led-session.md`](docs/workflows/codex-led-session.md)).
- Codex fleet: fail-closed merge of green PRs (`FULL_AUTO`), run-scoped state directories for
  concurrent fleets, a stale-lineage guard, and the extra helper tests. Written on 2026-07-22 and
  landed here.
- CI: [`.github/workflows/audit.yml`](.github/workflows/audit.yml) runs
  [`scripts/audit-public.sh`](scripts/audit-public.sh) on every push and pull request.
- Boundary doc sections "Published Elsewhere" and "How This Repo Stays Current".

### Changed

- Herdr is the default host for interactive sessions; tmux is the fallback. `claude-remote`
  carries the authorization record.
- The hybrid and lean skills run every Codex turn over the supervised channel instead of a raw
  sandbox-bypassing `codex exec` call.
- Model names removed from skills, docs, and templates. They appear only in the README's dated
  stack block. Scripts take env knobs with no default model.
- Black Box is named and linked as the durable memory adapter and is no longer on the audit's
  private-name denylist; the tracked denylist gained identifier shapes, and machine-local private names load from an
  untracked file.
- The audit's placeholder check skips fenced and inline code
  ([`scripts/prose-placeholders.py`](scripts/prose-placeholders.py)).
- Kindred systems records the eleven vendored and adapted skills with a per-skill ledger.

## 2026-08-19

### Added

- Kindred systems map ([`docs/kindred-systems.md`](docs/kindred-systems.md)), starting with
  Skills For Real Engineers.

### Changed

- Hero image redrawn as a field-manual plate.

## 2026-08-17

### Added

- Project trajectory and possible futures pattern
  ([`docs/concepts/project-trajectory.md`](docs/concepts/project-trajectory.md)).

## 2026-07-09

### Changed

- README polished as the repo's front door, with links to every referenced repo path.

## 2026-07-08

### Added

- Initial public export: sanitized workflow skills, reusable templates, core concept docs, and
  sanitized examples.
- Workflow diagram gallery ([`docs/diagrams.md`](docs/diagrams.md)).
- Public release audit ([`scripts/audit-public.sh`](scripts/audit-public.sh)).
