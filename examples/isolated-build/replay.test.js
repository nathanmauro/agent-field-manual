'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const { replay } = require('./replay.js');

for (const [name, agents, status, verified, fixApplied] of [
  ['clean', 3, 'verified', true, false],
  ['fixed', 6, 'verified', true, true],
  ['unfixed', 6, 'needs-attention', false, true],
  ['fixStopped', 4, 'needs-attention', false, false],
  ['silentReviewer', 6, 'error', false, true],
]) {
  test(name, async () => {
    const { result, agents: spent } = await replay(name);

    assert.equal(spent.length, agents);
    assert.equal(result.status, status);
    assert.equal(result.verified, verified);
    assert.equal(result.fixApplied, fixApplied);
  });
}

test('a finished fix is never reported as verified on the pre-fix verdicts', async () => {
  const { result } = await replay('unfixed');

  assert.equal(result.realIssuesFound, 1);
  assert.deepEqual(result.postFixRealIssues, ['No test for the empty list']);
});

test('a run never spends more than six agents and never runs a second fix', async () => {
  for (const name of ['clean', 'fixed', 'unfixed', 'fixStopped', 'silentReviewer']) {
    const { agents } = await replay(name);

    assert.ok(agents.length <= 6, name);
    assert.ok(agents.filter((label) => label === 'build:fix').length <= 1, name);
  }
});

test('the re-check is told which issues were fixed and judges the final diff', async () => {
  const { prompts } = await replay('fixed');
  const recheck = prompts['reverify:functional'];

  assert.match(recheck, /Judge the FINAL diff/);
  assert.match(recheck, /1\. No test for the empty list — parse\(\[\]\) throws/);
  assert.equal(prompts['verify:functional'].includes('FINAL diff'), false);
});

test('a missing re-check verdict stops at Re-verify instead of passing', async () => {
  const { result } = await replay('silentReviewer');

  assert.equal(result.stoppedAt, 'Re-verify');
});
