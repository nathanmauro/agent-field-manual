// A deterministic stand-in for one tab. No sockets, timers or terminal access.
'use strict';

const cases = {
  unchanged: 'Nothing moves',
  successor: 'A new session takes over the work',
  replaced: 'Someone reuses the tab',
  edited: 'The question changes',
  late: 'The tab changes just before typing',
  lost: 'The receipt gets lost',
};

function carriesWork(from, current, parents) {
  const visited = new Set();

  while (current && !visited.has(current)) {
    if (current === from) {
      return true;
    }

    visited.add(current);
    current = parents.get(current);
  }

  return false;
}

function deliver(draft, desk) {
  const question = desk.question;

  if (!question || question.id !== draft.question || question.revision !== draft.revision) {
    return 'Question changed';
  }

  // Resolve the question first. Looking it up can outlast the tab listing.
  const live = desk.tab;

  if (
    !live.ready ||
    draft.address !== live.address ||
    question.address !== live.address ||
    !carriesWork(draft.session, live.session, desk.parents) ||
    !carriesWork(question.session, live.session, desk.parents)
  ) {
    return 'Wrong session';
  }

  // The writer must compare the exact occupant again, even after a valid handoff.
  return desk.type(live.session, draft.text);
}

function sendOnce(draft, desk, receipts) {
  const { operation, address, session, question, revision, text } = draft;
  const key = JSON.stringify([address, session, question, revision, text.trim()]);
  const prior = receipts.get(operation);

  if (prior) {
    if (prior.key !== key) {
      return 'ID conflict';
    }

    return prior.outcome;
  }

  const entry = { key, outcome: 'Unknown' };

  receipts.set(operation, entry);
  entry.outcome = deliver(draft, desk);

  return entry.outcome;
}

function replay(name) {
  if (!Object.hasOwn(cases, name)) {
    throw new Error('Unknown case');
  }

  const draft = {
    address: 4,
    session: 'A',
    question: 'format',
    revision: 1,
    text: 'Use CSV.',
    operation: 'tap-1',
  };
  const writes = [];
  const receipts = new Map();
  const desk = {
    question: { address: 4, session: 'A', id: 'format', revision: 1 },
    tab: { address: 4, session: 'A', ready: true },
    parents: new Map(),
    type(expected, text) {
      if (name === 'late') {
        this.tab.session = 'X';
      }

      if (expected !== this.tab.session) {
        return 'Writer refused';
      }

      writes.push({ session: expected, text });

      return name === 'lost' ? 'Unknown' : 'Accepted';
    },
  };

  if (name === 'successor') {
    desk.tab.session = 'B';
    desk.parents.set('B', 'A');
  }

  if (name === 'replaced') {
    desk.tab.session = 'X';
  }

  if (name === 'edited') {
    desk.question.revision++;
  }

  const listed = desk.tab.session;
  const outcome = sendOnce(draft, desk, receipts);
  const retry = sendOnce(draft, desk, receipts);

  return { listed, occupant: desk.tab.session, outcome, retry, writes };
}

if (typeof module !== 'undefined') {
  module.exports = { cases, carriesWork, deliver, sendOnce, replay };

  if (require.main === module) {
    console.log('Tab 4 / session A asks for a format. You answer "Use CSV."');
    console.log('Each request runs twice with the same ID. X is unrelated.\n');

    for (const [name, label] of Object.entries(cases)) {
      const { outcome, retry, writes } = replay(name);
      const target = writes.length ? ' to ' + writes[0].session : '';
      const total = writes.length === 1 ? '1 write' : writes.length + ' writes';

      console.log(label.padEnd(36), outcome.padEnd(17), 'retry:', retry.padEnd(17), total + target);
    }

    console.log('\nOnly the simulator can see the write when the receipt is lost.');
  }
}
