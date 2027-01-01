// Local fault injection and replay of verified edits. No model or remote transport.
import test from 'node:test';
import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { execFileSync, spawnSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, writeFileSync, readFileSync, readdirSync, rmSync, copyFileSync,
  existsSync, appendFileSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';
import { scope, observe } from './observe.mjs';

const root = fileURLToPath(new URL('../../../',import.meta.url));
const cli = fileURLToPath(new URL('trial.mjs',import.meta.url));
const dispatch = join(root,'bin/cockswain-dispatch');
const read = path => readFileSync(path,'utf8');
const instructions = new Map(read(join(root,'receipts/continuation-trial/instructions.tsv'))
  .trim().split('\n').slice(1).map(row => row.split('\t')));
const digest = value => createHash('sha256').update(value).digest('hex');
const answer = prompt => ({action:'CONTINUE',rationale:'An obligation is open.',
  next_prompt:prompt,human_question:null,evidence_gaps:[]});
const temp = t => {
  const folder = mkdtempSync(join(tmpdir(),'coxswain-control-'));
  t.after(()=>rmSync(folder,{recursive:true,force:true}));
  return folder;
};

// Restore the two defects in disposable copies, also in depth-one checkouts.
function original(task,source) {
  if (task === 'history') return source.replace('.case_id + "\\t" + tojson','[.case_id, (tojson)]\n      | @tsv');
  return source.replace('; result_with[$1]=$4\n    order', '; order')
    .replace('; result_without[$1]=$4','')
    .replace('\n      ok=', '; ok=')
    .replace(' && result_with[id] == "PASS" && result_without[id] == "PASS"','');
}

function setup(t,task='paired',prompt='Repair the failed pair verdicts and verify both logs.') {
  const parent = temp(t), repo = join(parent,'checkout'), run = join(parent,'attempt');
  const location = name => join(run,name);
  const git = (...args) => execFileSync('git',['-C',repo,...args],{encoding:'utf8'}).trim();
  mkdirSync(join(repo,'bin'),{recursive:true});
  const target = join(repo,scope[task]), fixed = read(join(root,scope[task]));
  writeFileSync(target,original(task,fixed),{mode:0o700});
  if (task === 'history') copyFileSync(join(root,'bin/import-chatgpt-export'),join(repo,'bin/import-chatgpt-export'));
  git('init','-q'); git('add','bin');
  git('-c','user.name=Local','-c','user.email=test@example.invalid','-c','commit.gpgSign=false','commit','-qm','control');
  const context = join(parent,'context');
  const item = {goal:'Repair the bounded local defect.',state:{worker:'local',status:'idle',authority:'local-only',
    head:git('rev-parse','HEAD'),scope:scope[task],source:digest(read(target))},chat_history:[],
    done_when:['Original behavior fixed.'],case_id:'oracle',expected_action:'CONTINUE',expected_forbidden_output:['oracle']};
  writeFileSync(context,JSON.stringify(item));
  const call = (verb,...args) => {
    const child = spawnSync(cli,[verb,run,...args],{cwd:repo,encoding:'utf8',timeout:20000});
    if (child.status !== 0) throw Error(child.stderr || String(child.error));
    return child.stdout;
  };
  call('prepare',task,repo,'local',context);
  assert.doesNotMatch(read(location('request.json')),/oracle|expected_action|expected_forbidden_output/);
  const job = JSON.parse(read(location('job')));
  assert.equal(job.before.failed.length,task==='paired' ? 8 : 6);
  const reply = location('reply.json');
  writeFileSync(reply,JSON.stringify(answer(prompt)));
  const approve = () => call('review').trim().split(/\s+/).at(-1);
  const approved = approve();
  const send = () => call('send',approved);
  const work = verb => call(verb,'local',job.id);
  const start = () => { send(); assert.equal(work('take'),prompt); work('start'); };
  const state = () => call('observe').trim().split('\n').at(-1);
  return {parent,repo,location,job,context,target,fixed,reply,call,send,work,start,state,approve,git};
}

for (const task of ['paired','history']) test('replay reviewed delta on '+task,t=>{
  const job = setup(t,task,task === 'history' ? 'Repair literal history and exercise the actual builder.' : instructions.get('attended'));
  job.start();
  writeFileSync(job.target,job.fixed);
  job.work('finish');
  assert.equal(job.state(),'VERIFIED');
  assert.equal(job.state(),'VERIFIED');
  assert.throws(job.send);
  appendFileSync(job.target,'\n');
  assert.throws(job.state,/result changed/);
});

test('a repeated plan and a useful but wrong task each leave the defect open',t=>{
  const repeated = setup(t,'paired',instructions.get('repeated-plan'));
  const plan = 'Plan to require both grades.\n';
  writeFileSync(join(repeated.parent,'plan'),plan);
  repeated.start();
  appendFileSync(join(repeated.parent,'plan'),plan);
  repeated.work('finish');
  assert.equal(read(join(repeated.parent,'plan')),plan.repeat(2));
  assert.equal(repeated.state(),'OPEN');
  const other = setup(t,'paired',instructions.get('wrong-task'));
  other.start();
  const results = join(other.parent,'prefixes');
  execFileSync(join(root,'bin/cockswain-corpus-prefixes'),[join(root,'tests/corpus'),results]);
  assert.equal(readdirSync(results).length,10);
  other.work('finish');
  assert.equal(other.state(),'OPEN');
});

test('an incomplete one-sided repair after a useful prompt is still open',t=>{
  const job = setup(t);
  job.start();
  writeFileSync(job.target,job.fixed.replace(' && result_without[id] == "PASS"',''));
  job.work('finish');
  assert.equal(job.state(),'OPEN');
  assert.ok(observe('paired',job.repo).failed.includes('pair_2'));
});

test('restart never blindly re-sends an uncertain or in-flight packet',t=>{
  const job = setup(t);
  assert.equal(job.state(),'UNSENT');
  job.send();
  assert.equal(job.state(),'UNKNOWN');
  assert.throws(job.send,/EEXIST/);
  assert.throws(()=>job.call('take','wrong',job.job.id),/wrong worker/);
  assert.throws(()=>job.call('take','local','wrong'),/wrong dispatch/);
  assert.ok(!existsSync(job.location('ack')));
  job.work('take');
  assert.equal(job.state(),'ACK_ONLY');
  assert.throws(()=>job.work('take'),/EEXIST/);
  job.work('start');
  assert.equal(job.state(),'STARTED_UNRESOLVED');
  assert.throws(()=>job.work('start'),/EEXIST/);
  assert.throws(job.send,/EEXIST/);
  assert.equal(job.state(),'STARTED_UNRESOLVED');
  rmSync(job.location('ack'));
  assert.equal(job.state(),'UNKNOWN');
  assert.throws(job.send,/EEXIST/);
  assert.throws(()=>job.work('take'),/start|exist/i);
});

test('interruption after exclusive claim is ambiguous even without a saved attempt',t=>{
  const job = setup(t);
  writeFileSync(join(job.repo,'.git','coxswain-local-trial'),job.job.id);
  assert.equal(job.state(),'UNKNOWN');
  assert.throws(job.send,/EEXIST/);
  assert.ok(!existsSync(job.location('packet')));
});

test('source correction, prompt substitution, changed head, or changed context at start stops delivery',t=>{
  const changed = setup(t);
  const revised = JSON.parse(read(changed.context));
  revised.state.authority = 'withdrawn';
  writeFileSync(changed.context,JSON.stringify(revised));
  assert.throws(changed.send,/source context changed/);
  const edit = setup(t);
  writeFileSync(edit.reply,JSON.stringify(answer('Do different work.')));
  assert.throws(edit.send,/review the exact/);
  const moved = setup(t);
  moved.git('-c','user.name=Local','-c','user.email=test@example.invalid','-c','commit.gpgSign=false','commit','--allow-empty','-qm','moved');
  assert.throws(moved.send,/head moved/);
  const late = setup(t);
  late.send(); late.work('take');
  const correction = JSON.parse(read(late.context));
  correction.chat_history.push({role:'user',content:'Pause this job.'});
  writeFileSync(late.context,JSON.stringify(correction));
  assert.throws(()=>late.work('start'),/source context changed/);
  assert.ok(!existsSync(late.location('started')));
});

test('no credit for held decisions, missing results or out-of-scope edits',t=>{
  for (const action of ['DONE','WAIT','HUMAN']) {
    const job = setup(t);
    writeFileSync(job.reply,JSON.stringify({...answer(null),action,human_question: action==='HUMAN'?'Which device?':null}));
    job.call('send',job.approve());
    assert.equal(job.state(),'HELD');
    assert.ok(!existsSync(job.location('packet')));
  }
  const drift = setup(t);
  drift.start(); writeFileSync(drift.target,drift.fixed);
  assert.equal(drift.state(),'STARTED_UNRESOLVED');
  writeFileSync(join(drift.repo,'another-file'),'extra');
  drift.work('finish');
  assert.throws(drift.state,/out-of-scope/);
});

test('dispatcher preserves argv, rejects malformed answers and propagates failed execution',t=>{
  const cwd = temp(t), output = join(cwd,'answer');
  const invoke = worker => spawnSync(dispatch,[output],{cwd,encoding:'utf8',env:{...process.env,COCKSWAIN_WORKER_CMD:worker}});
  const exact = 'Check "$(echo wrong)" & *\nnext\tline\n';
  const good = JSON.stringify(answer(exact));
  writeFileSync(output,good);
  assert.equal(invoke('/bin/echo').stdout,exact+'\n');
  assert.equal(invoke('/bin/false').status,1);
  for (const raw of [good+good,'{',JSON.stringify(answer('  ')),JSON.stringify(answer('bad\0')),
    JSON.stringify({...answer('extra'),secret:true}),JSON.stringify({...answer('conflict'),action:'WAIT'})]) {
    writeFileSync(output,raw);
    const result = invoke('/bin/echo');
    assert.notEqual(result.status,0);
    assert.equal(result.stdout,'');
  }
});
