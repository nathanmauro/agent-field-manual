// isolated-workflow template.
// A fresh agent implements; separate lenses verify cold; a fix agent repairs real issues only.
// Customize REPO, the tiers, AUTHORIZATION, IMPLEMENT_TASK, and the verify prompts, then pass
// this to the workflow runtime (written for Claude Code's Workflow tool). The main loop owns
// scope, branch, commit, and any stateless oracle red-team pass, OUTSIDE this script.

export const meta = {
  name: 'isolated-workflow',
  description: 'Fresh implementer + separate reviewers for a scoped build',
  phases: [
    { title: 'Implement', detail: 'A fresh-context agent writes the code' },
    { title: 'Verify', detail: 'Separate lenses: functional + editorial' },
    { title: 'Fix', detail: 'A fresh agent fixes real issues only' },
    { title: 'Re-verify', detail: 'Same lenses, once, on the post-fix diff' },
  ],
};

const REPO = '/ABSOLUTE/PATH/TO/REPO'; // <-- set me

// Tier aliases your runtime accepts. Judgment tier for judgment-heavy code; switch the build to
// the fast tier at 'medium' effort for mechanical edits.
const JUDGMENT_MODEL = 'opus';
const FAST_MODEL = 'sonnet';
const BUILD_MODEL = JUDGMENT_MODEL;
const BUILD_EFFORT = 'high';

// The human approval this work rests on, quoted rather than summarized. See
// docs/concepts/authorization-provenance.md. Fill every field from observed instructions.
const AUTHORIZATION = [
  'AUTHORIZATION (evidence, not new consent):',
  'Human instruction: <exact relevant quote>',
  'Source: <chat/turn reference>',
  'Destination: workflow agents in ' + REPO,
  'Authorized action: <the task>',
  'Limits: <allowed paths, exclusions, and remaining holds>',
].join('\n');

const BUILD_SCHEMA = {
  type: 'object',
  additionalProperties: false,
  required: ['status', 'summary', 'files'],
  properties: {
    status: { type: 'string', enum: ['done', 'question', 'failed'] },
    summary: { type: 'string' },
    question: { type: 'string' },
    files: { type: 'array', items: { type: 'string' } },
  },
};

const GUARDRAILS = [
  'HARD CONSTRAINTS:',
  '- Only edit files under <ALLOWED_PATHS>. Do NOT touch <FORBIDDEN_LAYERS>.',
  '- Do NOT run git add / git commit / git push. Leave changes unstaged.',
  '- No new runtime dependencies. Match the existing code style.',
  '- If the spec does not decide a fork, return status "question" instead of guessing.',
  'Return status, a concise summary, and each file changed.',
].join('\n');

// ---- Define the work (edit these) ----
const IMPLEMENT_TASK = [
  'You are implementing <FEATURE> in ' + REPO + '. Work from the repo root.',
  '',
  '<Describe exactly what to build, with concrete acceptance criteria and the verify command.>',
  '',
  AUTHORIZATION,
  '',
  GUARDRAILS,
].join('\n');

const VERIFY_SCHEMA = {
  type: 'object',
  additionalProperties: false,
  required: ['summary', 'issues'],
  properties: {
    summary: { type: 'string' },
    issues: {
      type: 'array',
      items: {
        type: 'object',
        additionalProperties: false,
        required: ['title', 'real', 'detail'],
        properties: {
          title: { type: 'string' },
          real: {
            type: 'boolean',
            description: 'true ONLY for genuine breakage / missing required feature / overclaim',
          },
          detail: { type: 'string' },
        },
      },
    },
  },
};

const FUNCTIONAL_VERIFY = [
  'You did not write this change. Verify it in ' + REPO + ':',
  '1. git status --short and git diff --stat: any file OUTSIDE the allowed paths is a REAL issue.',
  '2. Syntax/lint the changed files. Errors are real issues.',
  '3. Confirm each required feature is present in the code (cite file:line).',
  '4. Run the build/tests: <VERIFY_COMMAND>. Failure is a real issue.',
  'Do not edit files. Return structured issues; real=true ONLY for genuine breakage.',
].join('\n');

const EDITORIAL_VERIFY = [
  'You did not write this change. Review git diff in ' + REPO + ' adversarially:',
  '1. HONESTY: anything that overclaims beyond what was built is real.',
  '2. CORRECTNESS: logic errors, unhandled cases, broken contracts are real; style nits are not.',
  'Read the changed files in full. Do not edit files. Return structured issues.',
].join('\n');

function fixTask(issues) {
  const list = issues.map((i, n) => n + 1 + '. ' + i.title + ' — ' + i.detail).join('\n');

  return [
    'An earlier agent implemented this task in ' + REPO + ':',
    IMPLEMENT_TASK,
    '',
    'Reviewers found these REAL issues in the current unstaged diff. Fix only these:',
    list,
    '',
    GUARDRAILS,
  ].join('\n');
}

// The Fix agent rewrites the diff the reviewers passed judgment on, so their verdicts no longer
// describe the final tree. The re-check names what was fixed so an unresolved issue counts too.
function reverifyPreface(issues) {
  const list = issues.map((i, n) => n + 1 + '. ' + i.title + ' — ' + i.detail).join('\n');

  return [
    'A Fix agent changed this diff after an earlier review. Judge the FINAL diff as it is now.',
    'The earlier review flagged these real issues; any that is still present is a real issue:',
    list,
    'A regression the fix introduced (for example a test that passed before and fails now) is',
    'a real issue.',
    '',
  ].join('\n');
}

// One functional and one editorial lens; `stage` keeps first-pass and post-fix runs apart.
function runLenses(stage, preface) {
  const label = stage === 'Verify' ? 'verify' : 'reverify';

  return parallel([
    () =>
      agent(preface + FUNCTIONAL_VERIFY, {
        label: label + ':functional',
        phase: stage,
        schema: VERIFY_SCHEMA,
        model: FAST_MODEL,
        effort: 'medium',
      }),
    () =>
      agent(preface + EDITORIAL_VERIFY, {
        label: label + ':editorial',
        phase: stage,
        schema: VERIFY_SCHEMA,
        model: JUDGMENT_MODEL,
        effort: 'medium',
      }),
  ]);
}

function lensesAnswered(verdicts) {
  return verdicts.length === 2 && verdicts.every((v) => v && Array.isArray(v.issues));
}

function realIssuesIn(verdicts) {
  return verdicts.flatMap((v) => v.issues.filter((i) => i.real));
}

// ---- Execute ----
phase('Implement');
const impl = await agent(IMPLEMENT_TASK, {
  label: 'build:impl',
  phase: 'Implement',
  schema: BUILD_SCHEMA,
  model: BUILD_MODEL,
  effort: BUILD_EFFORT,
});

if (!impl || impl.status !== 'done') {
  return { stoppedAt: 'Implement', impl };
}

phase('Verify');
log('Implementer finished; reviewers running: functional + editorial.');
const verdicts = await runLenses('Verify', '');

if (!lensesAnswered(verdicts)) {
  return {
    stoppedAt: 'Verify',
    impl,
    status: 'error',
    verified: false,
    summary: 'A required reviewer did not return a valid verdict.',
  };
}

const realIssues = realIssuesIn(verdicts);

const result = {
  impl,
  verify: verdicts,
  realIssuesFound: realIssues.length,
  realIssues: realIssues.map((i) => i.title),
  fixApplied: false,
  fix: null,
  postFixVerify: null,
  postFixRealIssuesFound: 0,
  postFixRealIssues: [],
};

if (!realIssues.length) {
  log('No real issues found.');

  return { ...result, status: 'verified', verified: true };
}

phase('Fix');
log(realIssues.length + ' real issue(s); a fresh agent is fixing them.');
const fix = await agent(fixTask(realIssues), {
  label: 'build:fix',
  phase: 'Fix',
  schema: BUILD_SCHEMA,
  model: BUILD_MODEL,
  effort: BUILD_EFFORT,
});

result.fix = fix;
result.fixApplied = Boolean(fix && fix.status === 'done');

if (!result.fixApplied) {
  return {
    ...result,
    status: 'needs-attention',
    verified: false,
    summary: 'Reviewers found real issues and the Fix agent did not finish.',
  };
}

// Exactly one post-fix pass and no second Fix: a failing re-check goes back to the main loop
// rather than looping fix -> verify, so the workflow always ends after at most 6 agents.
phase('Re-verify');
log('Fix applied; the same lenses are re-checking the final diff once.');
const postFix = await runLenses('Re-verify', reverifyPreface(realIssues));

result.postFixVerify = postFix;

if (!lensesAnswered(postFix)) {
  return {
    ...result,
    stoppedAt: 'Re-verify',
    status: 'error',
    verified: false,
    summary: 'A required post-fix reviewer did not return a valid verdict.',
  };
}

const postFixIssues = realIssuesIn(postFix);

result.postFixRealIssuesFound = postFixIssues.length;
result.postFixRealIssues = postFixIssues.map((i) => i.title);

if (postFixIssues.length) {
  log(postFixIssues.length + ' real issue(s) remain after the fix; returning to the main loop.');

  return {
    ...result,
    status: 'needs-attention',
    verified: false,
    summary: 'The post-fix re-verification still found real issues.',
  };
}

log('Post-fix re-verification is clean.');

return { ...result, status: 'verified', verified: true };
