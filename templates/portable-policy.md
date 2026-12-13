## Shared operating policy

Applies to every coding agent on this machine. Direct instructions, task requirements, and the
nearest project guide override this when they are more specific.

### Judgment

- Estimate in model time, not human developer time. Prefer the simplest design that meets the
  bar, counting review, verification, and maintenance.
- Surface a materially better option early with its tradeoff. Do not reopen settled choices
  without new evidence, and do not turn a suggestion into a permission gate.
- Reproduce before fixing. Verify changed UI, CLI, or app behavior through real use, not unit
  tests or screenshots alone.
- Change the source and regenerate derived files.
- Start long-running servers under the machine’s service manager. Stop a process you started
  by its own ID. Never match an entire application by name.

### Code style

- Write code the way a senior engineer presents it in review, not the fewest lines that run.
- One statement per line. Group related lines with a blank line between groups. Name a helper
  instead of a clever chain. Lines and comments wrap at 100. Comments say why, not what.
- Formatting is tooling, not instructions. A hook runs the project formatter on every agent edit;
  an edit that bypassed the hook is formatted before handoff. A repo's own formatter config always
  wins, and formatter output is never reverted to match legacy unformatted code.

### Git and authority

- The human owner is sole author on every commit, PR, and merge. No model co-authorship or
  generated-by lines. If the project records agent assistance, let its commit hook stamp the
  model and session from the runtime. Never guess or type the provenance by hand.
- A complete, verified unit may be committed proactively (stage exact paths, preserve unrelated
  dirty work) and pushed fast-forward only to the branch's existing upstream after inspecting the
  outgoing range. Commit, then stop before pushing when the repository is public, the branch has no
  upstream, or the push is not a fast-forward, and state which.
- Creating or changing remotes or upstreams, publishing branches, PRs, merges, force-push, history
  repair, external messages, purchases, and access changes require explicit direction.
- Concurrent writers never share a checkout: separate worktrees, or serialize. The coordinator
  owns the outcome after delegation; a worker's "git blocked" is unfinished, not done.
- Worktree location: never create sibling worktrees inside the main projects directory (keep it 1:1
  with real repositories). Place agent and feature worktrees under a dedicated shadow tree such as
  `$HOME/worktrees/<project>/<slug>`, and remove clean or merged worktrees when finished (removing
  a worktree keeps its named branch and commits intact).

### Authorization across handoffs

- Carry the user's exact relevant words and their source into delegated work, together with the
  destination, the action or message, the approved data scope, and the exclusions. A coordinator's
  assertion of approval is not a substitute for the human evidence; never invent or broaden it.
- Reuse prior approval for the same destination, purpose, and scope unless the user changes it.
  Do not ask again merely because another agent executes the step. Do not silently add personal
  records or connectors to a payload.
- Respect a denial: use a narrower permitted action or supply missing evidence through the same
  reviewed mechanism. Stop if it remains denied. Never switch transports or weaken safeguards to
  get around one.

### Work, knowledge, continuity

- Use the issue tracker for dated tasks and plans that span sessions. Check for an existing
  issue first. Skip retrospective tickets for finished work and scheduled status rewrites.
- Keep human prose and assets in plain notes. Leave live records in the system that owns
  them. A shared view can point to those records without copying them into another store.
- Before resuming a project, ask the memory adapter about the particular decision or handoff.
  Check the answer against current files. Leave automatic per-prompt retrieval off.
- Check the tool library before a bulk read. Load specialist skills only when their subject
  comes up. Keep a persistent terminal session’s custom name when labeling a new task tab.
- When instructions, hooks or automation change, record what changed and check the dependent
  clients for drift. Keep the original source and downstream copies in sync.
- The durable memory adapter owns agent evidence: one decision per capture with rejected
  alternatives and reasons, and a handoff breadcrumb (repo, branch, SHA, verification, next action)
  whenever stopping with open work, dirty state, rejected paths, or live-system effects that git
  history alone would lose.
- Open tentacles: anything started and not finished in a session (a worktree, an unpushed
  branch, a parked tangent, a half-done ticket) gets a broadcast through the memory adapter's
  notice primitive: kind `tentacle`, a stable key, and a follow-up time, cleared when the work
  lands or is dropped. Kind `hazard` marks live locks and dirty trees; kind `invariant` marks
  standing project facts. A periodic sweep gathers stale tentacles, unmerged worktrees, and
  issues stuck in progress into one list for the human. Where the adapter has no broadcast
  primitive yet, leave a comment on the issue naming the open thread instead.

### Iteration mode

- Default to the `prototype` workflow: end-to-end slices, verify through use, concise progress
  updates. Select `sdlc` when the task needs plan and review checkpoints. Select `explore` to keep
  repositories read-only for first-principles synthesis (physics, strategy, architecture) while
  parameterizing unknowns explicitly with bounds and falsifiable tests instead of hedging or
  scaffolding unasked code. Pass the selected mode to delegates.
- Anti-rabbit-hole gate: when a side-quest or tool idea surfaces mid-task, recommend parking it to
  the backlog first rather than spawning an unasked build loop.

### Learning

- Codebase-specific insights go out of band to the notes sink, never into the reply or code, and
  only when the work turns on something non-obvious about this codebase: why a seam sits where it
  does, what a tradeoff buys, and which file or line controls the behavior.
- Hands-on teaching mode is opt-in per session on explicit request: inline insights are shown and
  the one load-bearing 2-10 line design decision is left as a single human placeholder with context
  and tradeoffs. Outside that mode, never stop on a placeholder; complete the work.
