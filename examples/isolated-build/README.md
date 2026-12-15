# A fix is not a verdict

The [isolated workflow](../../skills/isolated-workflow/SKILL.md) hands a scoped change to a fresh
implementer, has two separate reviewers read the diff cold, and gives any real issues to a fix
agent. Until December the template stopped there and returned `fixApplied: true`. That field
says the fix agent finished. It says nothing about the diff the fix agent left behind, because
the reviewers had judged the diff before the fix.

The template now runs the same two reviewers once more on the final diff, tells them which
issues were fixed, and never runs a second fix. A run spends at most six agents.

From the repo root with Node.js 20 or newer, run

```sh
node examples/isolated-build/replay.js
node --test examples/isolated-build/replay.test.js
```

The replay loads the real [template](../../skills/isolated-workflow/templates/workflow.js) and
supplies scripted agents in place of the workflow runtime. No model is called.

| What the agents return                         | Agents | `fixApplied` | `status`          | `verified` |
| ---------------------------------------------- | ------ | ------------ | ----------------- | ---------- |
| Reviewers find nothing                         | 3      | false        | `verified`        | true       |
| A reviewer flags a missing test, fix lands     | 6      | true         | `verified`        | true       |
| The fix reports done, the re-check still flags | 6      | true         | `needs-attention` | false      |
| The fix agent asks a question instead          | 4      | false        | `needs-attention` | false      |
| A reviewer returns nothing on the re-check     | 6      | true         | `error`           | false      |

The third row is the one the old template got wrong. It would have returned `fixApplied: true`
and no other signal, and a coordinator reading that field could commit a diff no reviewer had
passed. Run the tests against the template before this change and eight of the nine fail.

This is a replay of the control flow, not of model behavior. The scripted reviewers always
agree with the script; real ones can miss an issue on both passes, which is what the optional
stateless red-team pass in the skill's post-flight is for.
