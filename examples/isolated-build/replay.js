// Runs the real isolated-workflow template against scripted agents. No models, network or git.
'use strict';

const { readFileSync } = require('node:fs');
const path = require('node:path');

const TEMPLATE = path.join(__dirname, '../../skills/isolated-workflow/templates/workflow.js');

const done = { status: 'done', summary: 'Changed the named files.' };
const clean = { issues: [] };
const missingTest = {
  issues: [{ title: 'No test for the empty list', detail: 'parse([]) throws', real: true }],
};

// Builders answer `done` unless a case says otherwise. Only the functional lens ever flags the
// missing test; the editorial lens stays clean, so each review pass has at most one real issue.
function scripted({ fix = done, firstPass, recheck }) {
  return (label) => {
    if (label === 'build:impl') {
      return done;
    }

    if (label === 'build:fix') {
      return fix;
    }

    const verdict = label.startsWith('verify') ? firstPass : recheck;

    if (verdict === null) {
      return null;
    }

    return label.endsWith(':functional') ? verdict : clean;
  };
}

const cases = {
  clean: {
    label: 'Reviewers find nothing',
    answer: scripted({ firstPass: clean, recheck: clean }),
  },
  fixed: {
    label: 'Fix lands, re-check is clean',
    answer: scripted({ firstPass: missingTest, recheck: clean }),
  },
  unfixed: {
    label: 'Fix reports done, issue remains',
    answer: scripted({ firstPass: missingTest, recheck: missingTest }),
  },
  fixStopped: {
    label: 'Fix agent asks a question',
    answer: scripted({
      fix: { status: 'question', summary: 'Which parser?' },
      firstPass: missingTest,
      recheck: missingTest,
    }),
  },
  silentReviewer: {
    label: 'A re-check returns no verdict',
    answer: scripted({ firstPass: missingTest, recheck: null }),
  },
};

// The template is a Workflow-tool script: top-level await and return, with agent(), parallel(),
// phase() and log() supplied by the runtime. Supply scripted versions and run its body as is.
function loadTemplate() {
  const source = readFileSync(TEMPLATE, 'utf8').replace('export const meta', 'const meta');
  const AsyncFunction = Object.getPrototypeOf(async () => {}).constructor;

  return new AsyncFunction('agent', 'parallel', 'phase', 'log', source);
}

async function replay(name) {
  const run = loadTemplate();
  const agents = [];
  const prompts = {};

  const agent = async (prompt, options) => {
    agents.push(options.label);
    prompts[options.label] = prompt;

    return cases[name].answer(options.label);
  };

  const parallel = (thunks) => Promise.all(thunks.map((thunk) => thunk()));
  const result = await run(
    agent,
    parallel,
    () => {},
    () => {}
  );

  return { result, agents, prompts };
}

module.exports = { cases, replay, TEMPLATE };

if (require.main === module) {
  (async () => {
    console.log(
      'One scoped build, five ways review can go. Agents are scripted; the template is real.\n'
    );
    console.log('Case'.padEnd(34), 'agents', 'fixApplied', 'status'.padEnd(16), 'verified');

    for (const [name, { label }] of Object.entries(cases)) {
      const { result, agents } = await replay(name);

      console.log(
        label.padEnd(34),
        String(agents.length).padEnd(6),
        String(result.fixApplied).padEnd(10),
        String(result.status).padEnd(16),
        result.verified
      );
    }

    console.log(
      '\nfixApplied says the Fix agent finished. Only verified says the final diff passed review.'
    );
  })();
}
