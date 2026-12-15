# Execution Path Triage

## The Problem

A coding agent with access to multi-agent orchestration tends to use it. Every task starts to
look like a reason for parallel research, a delegated build, and a verification fan-out, even
when the right move is a direct answer or a ten-line edit. The cost does not show up as a
failure; it shows up as tokens, time, and review load spent on paths that a moment of triage
would have ruled out.

The measured case behind this doc: one run that defaulted to the heaviest workflow used about
11.75M tokens across 317 agents and produced no diff. Research and verification accounted for 94%
of the agents and 86% of the output. Picking the right path, which is usually a leaner one, is the
largest cost lever in the system.

The same habit shows up in smaller choices: polling by hand instead of scheduling a check,
reading twenty files inline instead of asking one scoped subagent, or asking the human what a
memory store already knows.

## The Pattern

Put a near-free gate in the main loop before any non-trivial task. The gate does not spawn a
subagent to classify the work; classifying with a subagent costs more than most mistakes it
would prevent. It asks two questions, in order, and the human picks the answer.

### Question 1: Which stage?

Match the task to the discipline that fits where it is in its life. Work that is already
specified, or is not engineering work, matches nothing and goes straight to the engine question.

| Situation                                          | Discipline                                     |
| -------------------------------------------------- | ---------------------------------------------- |
| Fuzzy idea                                         | An interview that grills the plan              |
| Design question that needs something runnable      | A throwaway prototype                          |
| Multi-session build                                | A spec, published as one plan issue            |
| Fuzzy terminology, or a decision worth keeping     | Domain modeling and a decision record          |
| First-principles derivation, strategy, or red-team | A stateless specialist oracle query            |
| A merge, rebase, or cherry-pick stopped            | Conflict resolution from hunks, not full files |

Bugs, test-first work, and module design had their own rows until 2026-12-13. The skills behind
them had zero or one use in the previous 90 days, so they moved to a shelf (see
[Kindred Systems](../kindred-systems.md)) and the rows went with them. What replaced them is one
line: reproduce first, then pick an engine. A shelved discipline is still loaded when the human
asks for it by name.

### Question 2: Which engine?

| Signal in the task                                                      | Engine           |
| ----------------------------------------------------------------------- | ---------------- |
| A question or conversation, no tools needed                             | just-answer      |
| Hard math/physics derivation, mechanism design, or adversarial critique | stateless oracle |
| Multi-source research, no code change                                   | research         |
| Needs read-only investigation, then a plan the human approves           | plan first       |
| Well-specified single-surface change, a small ticket                    | direct build     |
| Multi-file build across disjoint surfaces                               | delegated build  |
| Many independent workers across repos, the browser, or workspace ops    | native swarm     |
| A finished diff                                                         | review           |

For a single difficult question I use a stateless specialist. I send the relevant facts,
the uncertainty and what would disprove a proposed answer. It gets one turn and no tools.
I check its reasoning against the code or a measurement in the original session. If the
specialist is unavailable I report that gap. For independent opinions across providers,
I use a [council](council-review.md).

A delegated build isolates the implementer in a fresh context and hands the finished diff to
separate verifier contexts that never saw the implementer's reasoning, with a stateless
adversarial oracle available on demand for high-stakes forks. By default this stays inside one
model family (an isolated same-vendor workflow). Codex runs only when the human names it, and
then in its own visible terminal tab with the task as its first prompt, where the human can watch
and steer it. That replaced a [supervised channel](supervised-delegation.md) on 2026-12-14; see
the retirement cadence below. Any client can run the gate; the question is the same across
clients, only the invocation syntax differs.

A native swarm hands wide, shallow work to a client whose coordinator posts tasks to a shared
board and whose workers claim and report on them. It fits cross-repository sweeps, status checks,
cleanups, browser work, and workspace or cloud-console operations. Workers that edit get their
own worktrees or run serially, and a worker that finds deep single-repository engineering hands
it back to the primary builder as a delegated build. See [Native Swarms](native-swarms.md).

### The engine split

The session I open and the workers it can call are separate choices. I can start in Codex
or Claude Code. In a Claude-led session I keep delegated builds in fresh Claude contexts
unless I ask for Codex by name. In a Codex-led session I can ask Claude for a review without
handing it the checkout. Either way, a wide sweep can go to the swarm client.

In November I described Codex as a standby. That came from counting a short stretch of
sessions after changing the delegation rule. It described delegation better than it described
the work I start myself. See the [dated setup](../../README.md#current-stack).

### The presentation

The gate shows the top two or three candidate paths, ranked, with the recommendation first. Each
carries a one-line reason it fits, a rough cost, and the model and effort that should run it:
the cheapest that does the job reliably. A candidate can be a stage discipline, an
engine, or one followed by the other. One option is always present: **print the command, don't
run it**, which shows the exact invocation for the chosen path and stops so the human can run it
themselves. In a client with a structured question UI the options are selectable; otherwise they
are a numbered list.

The heavy path never runs without the human's pick. When two paths are close, the gate
recommends the leaner one and says why.

### Flow rules

- Keep the interview and the spec in one unbroken context window, so the spec builds on the
  conversation and not on a summary of it. If the window nears its limit first, compact at the
  nearest phase boundary with an instruction naming what the spec needs; do not push on degraded.
- Implement each slice of the spec from a fresh context, working from the spec alone.
- A spec slice or ticket is already agent-ready. Hand it straight to a build engine with its full
  text (identifier, acceptance criteria, allowed paths, verification command), never a bare
  issue number. Do not re-spec or re-triage it.
- Work that is not a multi-session build skips the spec and is built in the interview's window.
- A question that conversation cannot settle goes to a prototype, and the answer comes back to
  the thread.

## Phase Boundaries

A phase is a chunk of work inside a session: the interview, the build, the QA. Decide what to do
with the context at the gap between two phases, never mid-phase. Ask these in order; the first
yes wins.

1. **Start fresh, or continue.** Does the next phase start a new goal, need an independent
   review, or follow a mistake that was corrected more than once? Write a handoff and open a new
   session: a reviewer that shares the builder's context is not independent, and a context that
   keeps repeating a corrected mistake is carrying it. Otherwise, does the next phase need this
   one verbatim? Continue. It costs nothing and loses nothing, so rule it out first. Interview to
   build is the standard yes.
2. **Clear.** Is everything here disposable for what comes next? Clearing is the cheapest move,
   but it is one-way: the reasons behind the work go with it.
3. **Handoff.** Is the work traveling to the other engine, another repo, or a later session?
   Write a handoff to the memory adapter and a seed for the next session. See
   [Handoffs and Continuity](handoffs-and-continuity.md).
4. **Subagent.** Is the next task scoped tightly enough to run unattended? Give it its own window
   and take back a report. Automated review is the standard case.
5. **Compact.** Otherwise compact, with an instruction that names what the next phase needs.
   It is the fallback, not the first reach: every earlier question is cheaper or more precise.

Clearing and compacting belong to the human. The agent recommends the move and stops; it runs a
handoff or a subagent itself.

## Reach For / Not

Beyond the gate, a short table of defaults covers the situations where habit picks the wrong
tool. It was derived from an audit of actual agent sessions, not written in advance.

| Situation                       | Reach for                          | Not                        |
| ------------------------------- | ---------------------------------- | -------------------------- |
| Recurring check while working   | A session-scoped loop              | Polling by hand            |
| Recurring job, no live steering | A scheduled routine                | Doing it when remembered   |
| Hard derivation or red-team     | A stateless zero-tool oracle       | Running a 2x model on bash |
| Answer spread across many files | An explore subagent                | Reading them all inline    |
| Build with independent parts    | An isolated delegated build        | One long serial session    |
| Fan-out across repos or systems | A [native swarm](native-swarms.md) | A hand-built worker bus    |
| Parallel agents that edit files | Separate worktrees, or serialize   | Two writers, one tree      |
| Costly-if-wrong decision        | A [council](council-review.md)     | One model's opinion        |
| A branch is done                | Code review, then behavior check   | Ad hoc checking            |
| Cleanup PR about to open        | A simplification pass              | The first working version  |
| Session ending with open work   | A handoff, one next action         | A quiet trail-off          |
| Resuming after a gap            | One anchor noun up front           | A bare "what's next"       |
| Where did this leave off?       | Query the memory adapter first     | Human as memory bus        |
| Has this turn finished?         | Ask the runner by turn id          | Reading timestamps or logs |

### Hard rules

1. **Environment-visible claims require observation.** A claim about what a screen, terminal,
   UI, or IDE shows needs a screenshot or an equivalent check before "done". This is the one
   verification class with a record of false successes.
2. **Ask the system that owns the state.** Continuity lives in the memory adapter; query it
   before claiming ignorance. Live execution lives in the runner; query it with the exact task or
   turn id. Memory activity is supporting evidence, not a completion or health signal. When
   implementation finishes, track the reviewers instead.
3. **End substantial sessions with a breadcrumb.** A handoff with the branch, the dirty state,
   and the next useful action. A resume anchored on a handoff starts quickly; a resume that has
   to reconstruct the state from git history does not.
4. **Loop or schedule, never babysit.** A loop recurs while the human is working and ends with
   the session. A schedule recurs whether or not anyone is there. Polling by hand is neither.

### Retirement cadence

The table is re-audited on a cadence. A tool that gets a written trigger rule and still has zero
uses two weeks later has either the wrong trigger or no remaining job. Fix the trigger or take
the tool off the active surface. A row nobody uses is noise that every agent still has to read.

An engine change starts the clock too. The cross-vendor engine went opt-in on 2026-11-16, so the
tools built mainly to drive it joined an existing watch item on a list due for review on
2026-11-30: the [multi-project fleet](fleet-execution.md), the shell-supervised worker bus behind
[supervised delegation](supervised-delegation.md), and a launcher that sprays queued tasks into
parallel sessions. The usage data made the call early, on 2026-11-21: the fleet, the leanest
cross-vendor build skill, and the spray launcher had zero real uses since the switch and were
archived as reference. The worker bus stayed, because it was the only transport for the opt-in
path and zero use under an opt-in rule looked like the rule working, not a dead tool.

That call was reversed on 2026-12-14. The worker bus, the cross-vendor build skill on top of it, and
the launcher that started Claude from Codex were removed from the private setup, because they were
not going to be used and every installed tool is text each agent still has to read. The opt-in path
now opens Codex as a visible terminal tab with the task as its first prompt, which needs no
transport of its own. The rules those tools had learned (inspect before restarting a quiet worker,
never trust a liveness heuristic over the runner) moved into the [isolated
workflow](../../skills/isolated-workflow/SKILL.md) rather than leaving with them. The cross-vendor
council seat stays regardless. Count real invocations, not mentions: skill lists in system prompts
make every tool look busy to a naive grep.

## Work Modes

Triage picks the path; the work mode picks the ceremony around it. There are three, selected per
task and carried into handoffs, compaction summaries, and delegate prompts.

- **Prototype** (the default): work autonomously through the smallest useful end-to-end slice,
  make routine reversible decisions without asking, verify changed behavior through its real
  user path, and give progress updates at milestones. No extra human checkpoints.
- **SDLC**: make the plan and acceptance criteria reviewable before implementation, implement in
  verifiable slices, have a fresh reviewer assess the actual diff, then present the result for a
  delivery checkpoint. A general wish to move fast is not approval of an unseen result.
- **Explore**: keep code repositories read-only while synthesizing from first principles (physics,
  strategy, architecture). Parameterize unmeasured inputs explicitly with bounds and falsifiable
  bench tests rather than hedging or scaffolding unasked repos, services, or dashboards. Distill
  conclusions into durable notes and decision records, and switch to `prototype` or `sdlc` only
  when an idea is explicitly promoted to a build.

### Anti-rabbit-hole gate and queue backpressure

Two guardrails keep autonomous momentum from turning into unreviewed inventory:

- **Anti-rabbit-hole gate.** When a side-quest or new tool idea surfaces mid-task, present a
  two-option gate (park to the backlog and finish the current objective first, or promote to an
  active slice now) instead of immediately building the tangent.
- **Queue backpressure.** Unattended background pipelines carry an explicit ready-backlog ceiling.
  When prepared items awaiting human review or submission reach the ceiling, background generation
  pauses automatically while high-priority inbound responses and explicit human picks stay live.

Since 2026-12-13 the mode skill itself sits on the shelf; prototype is the default stated in
one line of the shared policy, and the other two load when asked for by name.

None of the modes grant permissions, waive required checks, or relax the
[shared operating policy](one-policy-two-engines.md). The fleet's PLAN mode is the same idea as
the SDLC plan gate, applied per project; see [Fleet Execution](fleet-execution.md).

## How To Apply It

Run the gate before any task that might reach for a multi-agent build, and before any task the
human asks "what's the best way to do this?" about. Keep the gate in the main loop. Present
ranked options with the print-only option included and wait for the pick.

Write the stage and engine tables in terms of the disciplines and engines the installed clients
actually provide, and keep one table for every client rather than one per client. Start the
Reach For / Not table from an audit of real sessions, not from a wish list, and put a two-week
retirement check on the calendar when a row is added: if a tool or skill gets zero uses two weeks
after receiving an explicit trigger rule, fix the trigger or take it off the active surface.

Keep the gate itself small. The private version is a short skill file that maps each situation
to one section of a linked reference, so a session loads the section it needs instead of the
whole rubric.

State the work mode once when it changes, and pass it explicitly to every delegate.

## Failure Modes

A gate that spawns a classifier subagent costs more than the mistakes it prevents. A gate that
runs the heavy path without a pick is not a gate. Re-triaging tickets that are already
agent-ready repeats work and drifts from the spec. Compacting as the first reach, instead of the
last, throws away context that continuing or a handoff would have kept. A playbook written from
intuition instead of usage fills up with rows that never fire, and without a retirement cadence
it only grows. A work mode treated as a permission switch ends up waiving a check it was never
allowed to touch.

## Related

- [Supervised Delegation](supervised-delegation.md): the cross-vendor channel this setup used
  until 2026-12-14.
- [Council Review](council-review.md): the path for decisions that are costly if wrong.
- [Handoffs and Continuity](handoffs-and-continuity.md): what a phase-boundary handoff writes.
- [Native Swarms](native-swarms.md): board-coordinated fan-out and the isolation rule.
- [`isolated-workflow`](../../skills/isolated-workflow/SKILL.md): the default delegated build.
- [One Policy, Three Clients](one-policy-two-engines.md): the shared rules every client triages
  under.
- [Fleet Execution](fleet-execution.md): PLAN, DO, and FULL_AUTO across several projects.
- [Codex from Claude](../workflows/codex-from-claude.md): the cross-vendor build, as it ran over
  that channel.
