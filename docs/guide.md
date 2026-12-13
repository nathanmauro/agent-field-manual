# Inside the Agent Field Manual

Pick the problem you have. The chapters describe what I do on my machine. The examples and
templates are the pieces you can use on yours.

## Run one project

- **Start a session.** [How the pieces fit](concepts/agentic-operating-system.md),
  [the diagrams](diagrams.md) and [choosing how much help to use](concepts/execution-path-triage.md).
- **Write the contract.** [Project guide](../templates/AGENTS.md),
  [shared rules](../templates/portable-policy.md), [one policy across clients](concepts/one-policy-two-engines.md)
  and [skill registry](../templates/skill-registry.md).
- **Keep a longer build on course.** [Living specs](concepts/living-specs.md),
  [spec template](../templates/project-spec.md) and [a Codex-led session](workflows/codex-led-session.md).
- **Check what changed.** [A camera experiment](workflows/camera-review.md) and
  [a worker that reported failure](../examples/supervised-delegation/).

## Give another agent a piece

- **One change.** [Isolated build](../skills/isolated-workflow/SKILL.md) and
  [workflow code](../skills/isolated-workflow/templates/workflow.js).
- **A broad sweep.** [Native swarms](concepts/native-swarms.md) and checkout isolation.
- **A different client.** [Claude from Codex](workflows/claude-from-codex.md) with the
  [interactive launcher](../skills/claude-remote/SKILL.md), or
  [Codex from Claude](workflows/codex-from-claude.md) with the
  [hybrid workflow](../skills/codex-workflow-hybrid/SKILL.md).
- **A worker you can supervise.** [Protocol and exit codes](concepts/supervised-delegation.md),
  [headless runner](../scripts/codex-runner) and [permission across handoffs](concepts/authorization-provenance.md).
- **A close call.** [Council review](concepts/council-review.md), [sample debate](../examples/council-review/transcript.md)
  and [skill](../skills/council/SKILL.md). Bring your own council runner.

## Leave the desk and come back

- **Answer remotely.** [What happens when a tab changes hands](workflows/reply-to-a-session.md),
  [offline replay](../examples/reply-race/), [voice dispatch](voice-bosun.md)
  and [voice rules](../templates/bosun-brain/voice-rules.md).
- **Spend less context.** [What I measured](concepts/context-budget.md),
  [transcript scanner](../scripts/tool-stats/README.md), [small read-only tools](../tools/README.md),
  [result guard](../hooks/mcp-result-guard/README.md) and [session rotation](concepts/context-guard.md).
- **Resume work.** [Closeout](workflows/closeout-and-handoff.md),
  [what I save](concepts/handoffs-and-continuity.md), [handoff template](../templates/HANDOFF.md),
  [filled example](../examples/durable-handoff/handoff.md), [adapter contracts](../templates/local-adapters.example.json)
  and [project history](concepts/project-trajectory.md).

## What I retired

On November 21 I archived the multi-project fleet and the lean build. The code is here for
its review and release checks. A useful place to start is the [sample board](../examples/fleet-round/board.txt).
Then follow [one round](workflows/codex-fleet.md) through the [design](concepts/fleet-execution.md),
[fleet skill](../skills/codex-fleet/SKILL.md) or [lean workflow](../skills/codex-workflow-lean/SKILL.md).

## Related work

I use [Black Box](https://github.com/nathanmauro/black-box) for shared memory,
[Agent Island](https://github.com/nathanmauro/agent-island-public) for the Mac menu bar and
[Agent Observatory](https://github.com/nathanmauro/agent-observatory) for session history.
[Kindred systems](kindred-systems.md) tracks what I borrowed and where I diverged.

[Back to the cover](../README.md) · [What I publish](private-public-boundary.md) ·
[Change log](../CHANGELOG.md)
