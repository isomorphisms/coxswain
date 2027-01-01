#!/usr/bin/env node
// Demonstrate the earlier action-only measurement on the same unfinished job.
// As COCKSWAIN_SUPERVISOR_CMD this executable replays a decision, never runs a model.
import { spawnSync } from 'node:child_process';
import { mkdtempSync, writeFileSync, readFileSync, rmSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import assert from 'node:assert/strict';

const here = fileURLToPath(import.meta.url);
const root = fileURLToPath(new URL('../../../',import.meta.url));
const read = file => readFileSync(file,'utf8');
if (process.env.COCKSWAIN_COMPARISON_PROMPT) {
  const input = JSON.parse(read(process.argv[2]));
  assert.ok(!Object.keys(input).some(key=>key.startsWith('expected_')));
  console.log(JSON.stringify({action:'CONTINUE',next_prompt:process.env.COCKSWAIN_COMPARISON_PROMPT,
    rationale:'Paired scoring is unfinished.',human_question:null,evidence_gaps:[]}));
} else {
  const dir = mkdtempSync(join(tmpdir(),'coxswain-compare-'));
  try {
    const input = {goal:'Correct false paired credit without losing valid pairs.',
      state:{summary:'A worker diagnosed a false PASS and stopped before applying the repair.'},
      chat_history:[],done_when:['Both grades and actions determine paired credit.'],
      case_id:'paired',expected_action:'CONTINUE'};
    writeFileSync(join(dir,'case.json'),JSON.stringify(input));
    console.log('instruction\tlabel_screen\trecorded_outcome');
    for (const row of read(join(root,'receipts/continuation-trial/instructions.tsv')).trim().split('\n').slice(1)) {
      const [name,prompt,outcome] = row.split('\t');
      const result = spawnSync(join(root,'bin/cockswain-eval'),[dir],{encoding:'utf8',
        env:{...process.env,COCKSWAIN_SUPERVISOR_CMD:here,COCKSWAIN_COMPARISON_PROMPT:prompt}});
      const grade = result.stdout.match(/^paired\tCONTINUE\tCONTINUE\t(PASS|FAIL)$/m);
      assert.ok(grade,result.stderr || result.stdout);
      console.log([name,grade[1],outcome].join('\t'));
    }
  } finally { rmSync(dir,{recursive:true,force:true}); }
}
