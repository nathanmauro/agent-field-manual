# One answer, six ways the tab can change

An agent in tab 4 asks for an export format. You reply “Use CSV.” Now replay that request twice
with the same operation ID. Which session gets the text, and how many times?

From the repo root with Node.js 20 or newer, run

```sh
node examples/reply-race/replay.js
node --test examples/reply-race/replay.test.js
```

| What happens before delivery            | Sender sees      | Simulated terminal sees |
| --------------------------------------- | ---------------- | ----------------------- |
| Session A is still there                | Accepted         | A gets one copy         |
| Session B took over A’s work            | Accepted         | B gets one copy         |
| Unrelated session X took the tab        | Wrong session    | No writes               |
| A changed the question                  | Question changed | No writes               |
| X took the tab after the final lookup   | Writer refused   | No writes               |
| The writer typed, then lost its receipt | Unknown          | A gets one copy         |

In the last row the sender can’t see the right-hand column. An automatic retry with a **new** ID
could type the same answer twice. Reusing the original ID returns the same uncertain result.

[Read the implementation](replay.js) or [see what broke on my desk](../../docs/workflows/reply-to-a-session.md).
This is a small reconstruction of the checks. The example uses fixed inputs, one in-memory map per
case and a synchronous writer. It has no network, expiry, background processes or access to a real
terminal. In the live system, the cache lasts ten minutes or until the process exits.
