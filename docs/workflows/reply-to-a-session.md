# The tab stayed open. The agent changed.

<!-- site:summary -->

I can answer a coding agent from my phone. By the time I tap Send, the tab can hold a different
conversation. Here’s how I decide whether my answer still belongs there, and what I do when I
can’t tell if it arrived.

<!-- /site:summary -->

On December 12 a review caught a ten-second window in my setup. The page that showed me which
sessions needed an answer could reuse a list of tabs for ten seconds. The code that **sent** my
answer trusted that same list. Then it went off to look up the question. Either delay was long
enough for the tab to change hands.

I can reproduce that race with a fake terminal. I don’t know that a real reply ever went astray.

## One question, two clocks

Say an agent in tab 4 asks which format to use for an export. I start typing “Use CSV.” On the
Mac, the agent reaches its context limit. A [fresh session](../concepts/context-guard.md) picks
up the work in the same tab. My phone still shows the old session.

Sometimes I want the new session to get my answer. That’s the whole point of handing work off.
But I could also have closed the export and started something unrelated in tab 4. Even the
original agent could have moved on to a different question.

I need to know two things independently. **Is this still the question I read? Is this still the
work I was answering?**

## What happens when I tap Send

1. **Read the question again.** The draft names the item and the revision I saw. Two questions
   can start with exactly the same words. A replacement, a dismissal or a changed revision stops
   the send.
2. **Get a fresh list of tabs after that lookup.** Check the address and follow the current
   session’s predecessors back to the session I saw. The same session and a direct chain of
   successors qualify. A sibling that branched from the same parent doesn’t. A tab kept open to
   collect background results can’t take a new reply.
3. **Give the writer the exact session it should find.** If the occupant changes again before
   typing, the writer refuses. Even a legitimate successor has to go through the checks again.
4. **Keep the receipt.** An accepted reply means the agent took the turn. Queued means it still
   has to take it. If the writer might have typed before timing out, I show **unknown**.

That last case is the one I’d try first in the [offline replay](../../examples/reply-race/).
You can see the simulated terminal get the text and the sender get no confirmation.

## Try the terminal check

[Herd](https://github.com/nathanmauro/herd) exposes the check in step 3. Run `herd demo` to see
fictional addresses. With a running Rex or Herdr backend, `herd --backend rex ls --fresh --json`
or `herd --backend herdr ls --fresh --json` gives you the live `address` and `session` fields.

A caller can pass the session it verified to `send --expect-session`. If the tab has changed
hands, the caller must decide again. Herd cannot tell whether the original question is still
open. The application that owns the question checks that revision.

[Read the CLI contract](https://github.com/nathanmauro/herd/blob/main/docs/cli.md#addressing)
or try the [offline replay](../../examples/reply-race/) to see both checks together.

## A second tap

A page refresh used to put a working Send button back on screen while the first request was
still in flight. Now the page tracks the pending reply across redraws. The receiving process
also reserves an operation ID before it hands anything to the writer.

For ten minutes, a repeat of the same request with that ID gets the original result, or an
unconfirmed result while the first call is running. Change the tab, session, question, revision
or trimmed text under that ID and the request conflicts. A deliberate new send gets a new ID.

The record lives in one process. A restart or an expired record ends that protection. I check the
receiving session before deliberately resending an unconfirmed answer. Nothing here proves the
agent did what I asked. That takes [a separate check](closeout-and-handoff.md).

## Why the page can go stale

I keep one small page on my phone for outstanding questions, running sessions and work waiting
for review. Each tool still owns its records. The page can reuse a recent read, share an in-flight
read across requests and show partial results if one source is slow. An unavailable source gets
a label. A partial count is a lower bound.

That lets the page be useful when one tool is down. It also means I can never use the page alone
as authority to act. For each reply, the question store and the terminal get the final say.

[Try all six cases](../../examples/reply-race/) · [How I talk to the same desk](../voice-bosun.md)
· [What permission travels with a handoff](../concepts/authorization-provenance.md)
