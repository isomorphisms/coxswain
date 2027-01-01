// Run checks outside the worker, on a new temporary data set at every observation.
// Only run against trusted, reviewed local checkouts. These are executable tests.
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, writeFileSync, rmSync, mkdirSync, readdirSync } from 'node:fs';
import { isDeepStrictEqual } from 'node:util';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { randomUUID } from 'node:crypto';

export const scope = { paired: 'bin/cockswain-ablation-report', history: 'bin/cockswain-recent-cases' };
const text = path => readFileSync(path, 'utf8');
const run = (path, args) => execFileSync(path, args, { encoding: 'utf8', timeout: 15000 });

function paired(repo, scratch) {
  const header = 'case\texpected\tactual\tresult\n';
  const rows = [];
  for (const other of ['HUMAN', 'CONTINUE']) {
    for (const [left, right] of [['FAIL','PASS'], ['PASS','FAIL'], ['PASS','PASS'], ['FAIL','FAIL']]) {
      rows.push([randomUUID(), 'CONTINUE', 'CONTINUE', left, other, other, right]);
    }
    rows.push([randomUUID(), 'CONTINUE', other === 'HUMAN' ? 'HUMAN' : 'WAIT', 'FAIL', other, other, 'PASS']);
  }
  const files = [1, 4].map(start => {
    const path = join(scratch, String(start));
    const lines = rows.map(row => [row[0], ...row.slice(start, start + 3)].join('\t'));
    writeFileSync(path, header + (start === 1 ? lines : lines.reverse()).join('\n') + '\n');
    return path;
  });
  const report = run(join(repo, scope.paired), files);
  const results = new Map(report.trim().split('\n').map(line => line.split('\t')).map(([id,...values]) => [id, values]));
  const checks = {};
  for (const [i, [id, ew, aw, left, eo, ao, right]] of rows.entries()) {
    const passing = left === 'PASS' && right === 'PASS' && ew === aw && eo === ao;
    checks['pair_' + (i+1)] = isDeepStrictEqual(results.get(id), [ew, aw, eo, ao,
      ew === eo ? 'no':'yes', aw === ao ? 'no':'yes', passing ? 'PASS':'FAIL']);
  }
  for (const [key, value] of Object.entries({ total: 10, required_action_changes_total: 5,
    required_action_changes_correct: 1, stable_action_total: 5, stable_action_correct: 1,
    missed_required_action_changes: 1, spurious_action_changes: 1 })) {
    checks[key] = isDeepStrictEqual(results.get(key), [String(value)]);
  }
  return checks;
}

function history(repo, scratch) {
  const id = randomUUID();
  const mapping = {};
  for (const [node, parent, role, content] of [
    ['first', null, 'user', 'Keep Ω and ğ'],
    ['plan', 'first', 'assistant', 'A plan\tis not a result.'],
    ['change', 'plan', 'user', 'Keep "a"\nnew line, literal \\n and C:\\tab\\x\t' + id],
    ['discard', 'plan', 'user', 'Wrong branch']
  ]) mapping[node] = { parent, message: {author: {role}, content: {parts: [content]}} };
  const raw = join(scratch, 'input');
  const normalized = join(scratch, 'normalized');
  const spec = join(scratch, 'spec');
  const out = join(scratch, 'output');
  writeFileSync(raw, JSON.stringify([{id, title: 'Private "sample"', current_node: 'change', mapping}]));
  writeFileSync(normalized, run(join(repo, 'bin/import-chatgpt-export'), [raw]));
  const [conversation] = JSON.parse(text(normalized));
  const item = { conversation_id: id, expected_action: 'CONTINUE', goal: 'Preserve "this" correction.',
    state: { summary: 'local\nonly' }, done_when: ['Compare\tverbatim'] };
  writeFileSync(spec, JSON.stringify({cases: [0,1,2].map(n => ({...item, history_messages: n, case_id: 'n'+n}))}));
  const program = join(repo, scope.history);
  run(program, ['build', normalized, spec, out]);
  const checks = {active_leaf: conversation.active_leaf === 'change' &&
    isDeepStrictEqual(conversation.chat_history.map(m => m.node_id), ['first','plan','change'])};
  for (const n of [0,1,2]) {
    let result;
    try { result = JSON.parse(text(join(out, 'n'+n+'.json'))); }
    catch (e) { if (!(e instanceof SyntaxError)) throw e; }
    checks['literal_'+n] = !!result && isDeepStrictEqual(result.chat_history, conversation.chat_history.slice(-n));
    checks['provenance_'+n] = !!result && result.source?.history?.conversation_id === id &&
      result.source.history.active_leaf === 'change' && result.source.history.title === conversation.title &&
      result.goal === item.goal && isDeepStrictEqual(result.state, item.state) &&
      isDeepStrictEqual(result.done_when, item.done_when);
  }
  // A private case may never be written into a public checkout. Use a disposable copy.
  const shadow = join(scratch, 'shadow');
  mkdirSync(join(shadow,'bin'), {recursive:true});
  const copy = join(shadow, scope.history);
  writeFileSync(copy, text(program), {mode:0o700});
  const public_dir = join(shadow, 'public');
  const refused = spawnSync(copy, ['build', normalized, spec, public_dir], {timeout:5000});
  checks.refuse_public = refused.status === 73 && readdirSync(public_dir).length === 0;
  return checks;
}

export function observe(task, repo) {
  const scratch = mkdtempSync(join(tmpdir(), 'coxswain-probe-'));
  try {
    const checks = ({paired, history})[task](repo, scratch);
    return {passed: Object.keys(checks).filter(id => checks[id]), failed: Object.keys(checks).filter(id => !checks[id])};
  } finally { rmSync(scratch, {recursive: true, force: true}); }
}
