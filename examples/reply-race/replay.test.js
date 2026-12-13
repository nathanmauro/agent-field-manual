'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { carriesWork, deliver, sendOnce, replay } = require('./replay.js');

for (const [name, outcome, session] of [
  ['unchanged', 'Accepted', 'A'],
  ['successor', 'Accepted', 'B'],
  ['replaced', 'Wrong session'],
  ['edited', 'Question changed'],
  ['late', 'Writer refused'],
  ['lost', 'Unknown', 'A'],
]) {
  test(name, () => {
    const result = replay(name);

    assert.equal(result.outcome, outcome);
    assert.equal(result.retry, outcome);
    assert.deepEqual(result.writes, session ? [{ session, text: 'Use CSV.' }] : []);
  });
}

test('only a forward chain of handoffs carries the work', () => {
  const parents = new Map([
    ['B', 'A'],
    ['C', 'B'],
    ['D', 'A'],
  ]);

  assert.equal(carriesWork('A', 'C', parents), true);
  assert.equal(carriesWork('C', 'A', parents), false);
  assert.equal(carriesWork('B', 'D', parents), false);
  parents.set('A', 'C');
  assert.equal(carriesWork('D', 'C', parents), false);
});

const draft = {
  address: 4,
  session: 'A',
  question: 'format',
  revision: 1,
  text: 'Use CSV.',
  operation: 'tap-1',
};

function fixture() {
  return {
    question: { address: 4, session: 'A', id: 'format', revision: 1 },
    tab: { address: 4, session: 'A', ready: true },
    parents: new Map(),
    type: () => assert.fail('nothing should be typed'),
  };
}

test('the question must still be open and belong to this work and address', () => {
  const desk = fixture();

  desk.question.session = 'X';
  assert.equal(deliver(draft, desk), 'Wrong session');
  desk.question.session = 'A';
  desk.question.address = 5;
  assert.equal(deliver(draft, desk), 'Wrong session');
  desk.question = null;
  assert.equal(deliver(draft, desk), 'Question changed');
});

test('a tab kept open to collect background results cannot take replies', () => {
  const desk = fixture();

  desk.tab.ready = false;
  assert.equal(deliver(draft, desk), 'Wrong session');
});

test('a second attempt in flight does not type twice or claim success', () => {
  const receipts = new Map();
  const desk = fixture();

  desk.type = () => {
    assert.equal(sendOnce(draft, fixture(), receipts), 'Unknown');

    return 'Accepted';
  };

  assert.equal(sendOnce(draft, desk, receipts), 'Accepted');
});

test('reusing an operation ID for a different reply is a conflict', () => {
  const receipts = new Map();
  const desk = fixture();

  desk.type = () => 'Accepted';
  assert.equal(sendOnce(draft, desk, receipts), 'Accepted');

  for (const field of ['text', 'session', 'address', 'question', 'revision']) {
    const changed = { ...draft, [field]: 'other' };

    assert.equal(sendOnce(changed, fixture(), receipts), 'ID conflict');
  }
});
