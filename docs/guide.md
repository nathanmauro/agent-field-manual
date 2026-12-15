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
- **Check what changed.** [A camera experiment](workflows/camera-review.md).

## Give another agent a piece

- **One change.** [Isolated build](../skills/isolated-workflow/SKILL.md),
  [workflow code](../skills/isolated-workflow/templates/workflow.js) and an
  [offline replay of its review loop](../examples/isolated-build/).
- **A broad sweep.** [Native swarms](concepts/native-swarms.md) and checkout isolation.
- **A different client.** Only when I name it, and then in its own visible terminal tab with
  the task as its first prompt, opened with [Herd](https://github.com/nathanmauro/herd).
- **Carry the approval.** [Permission across handoffs](concepts/authorization-provenance.md).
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

On December 14 I retired the cross-vendor channel, because I wasn't using it: the
[hybrid build](../skills/codex-workflow-hybrid/SKILL.md), the
[Claude launcher](../skills/claude-remote/SKILL.md), the [headless runner](../scripts/codex-runner)
and its [contract](concepts/supervised-delegation.md). The files and tests are unchanged. The
[run that stopped on exit code 11](../examples/supervised-delegation/) shows the contract at work,
and [Codex from Claude](workflows/codex-from-claude.md) and
[Claude from Codex](workflows/claude-from-codex.md) describe how the two were driven.

## Session tools

These projects work independently. Pick the one that answers the question in front of you.

| Question                                     | Where to look                                                                                                      |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| Which session needs me?                      | [Herd](https://github.com/nathanmauro/herd) lists Rex, Herdr and T3 Code sessions in a terminal.                   |
| Can I answer from my phone?                  | [Rex App](https://github.com/nathanmauro/rex-app) connects to Rex and Herdr from a phone, tablet or second Mac.    |
| What would cleanup remove?                   | [Salvo](https://github.com/nathanmauro/salvo) animates a fictional cleanup and can preview a live Herd plan.       |
| Which command failed?                        | [turnfold](https://github.com/nathanmauro/turnfold) reads Claude Code and Codex transcripts.                       |
| Why did we choose this approach?             | [Black Box](https://github.com/nathanmauro/black-box) keeps decisions, evidence and handoffs for the next session. |
| Can my Mac alert me when a turn needs input? | [Agent Signals](https://github.com/nathanmauro/agent-signals) delivers notifications and can focus a Ghostty pane. |

To try the workflow without installing any of them, run the [reply replay](../examples/reply-race/)
and compare it with the [handoff example](../examples/durable-handoff/handoff.md).

## Related work

[Agent Island](https://github.com/nathanmauro/agent-island-public) and
[Agent Observatory](https://github.com/nathanmauro/agent-observatory) are archived.
They show earlier approaches to the menu bar and session history.
[Kindred systems](kindred-systems.md) tracks what I borrowed and where I diverged.

[Back to the cover](../README.md) · [What I publish](private-public-boundary.md) ·
[Change log](../CHANGELOG.md)
