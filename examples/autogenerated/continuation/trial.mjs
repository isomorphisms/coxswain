#!/usr/bin/env node
// One attended opportunity per registered worktree. No polling, remote services or automatic retries.
import assert from 'node:assert/strict';
import { createHash, randomUUID } from 'node:crypto';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, realpathSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { validated } from './dispatch.mjs';
import { observe, scope } from './observe.mjs';

process.umask(0o077);
const here = fileURLToPath(import.meta.url);
const root = fileURLToPath(new URL('../../../', import.meta.url));
const bin = name => join(root,'bin','cockswain-'+name);
const hash = data => createHash('sha256').update(data).digest('hex');
const read = path => readFileSync(path,'utf8');
const execute = (program,args,env=process.env) => execFileSync(program,args,{env,encoding:'utf8',timeout:30000});
const [operation, directory, ...args] = process.argv.slice(2);
const run = resolve(process.env.COCKSWAIN_TRIAL_PACKET || directory);
const file = name => join(run,name);
const save = (name,data) => writeFileSync(file(name),data,{flag:'wx',mode:0o600});
const load = name => read(file(name));
const exists = name => existsSync(file(name));
const put = (name,value) => save(name, JSON.stringify(value,null,2)+'\n');
const get = name => JSON.parse(load(name));
const git = (repo,...args) => execute('git',['-C',repo,...args]).trimEnd();
const target = job => join(job.repo,scope[job.task]);
const digest = job => hash(readFileSync(target(job)));
const claim = job => join(git(job.repo,'rev-parse','--absolute-git-dir'),'coxswain-local-trial');
const binding = job => hash(JSON.stringify([job,load('context'),load('request.json'),load('reply.json')]));
const instruments = () => [here, fileURLToPath(new URL('observe.mjs',import.meta.url)),
  bin('supervise'), bin('dispatch'), join(root,'schemas/supervisor-result.jq'),
  join(root,'prompts/supervisor.md')].map(path => hash(readFileSync(path)));

function fresh(job, after=false) {
  assert.equal(realpathSync(job.repo),job.repo);
  assert.equal(git(job.repo,'rev-parse','HEAD'),job.head,'head moved');
  assert.equal(git(job.repo,'symbolic-ref','HEAD'),job.branch,'branch moved');
  assert.equal(hash(load('context')),job.context,'context changed');
  assert.equal(hash(read(job.context_path)),job.context,'source context changed');
  assert.equal(hash(load('request.json')),job.request,'request changed');
  assert.deepEqual(instruments(),job.instruments,'trial code or contract changed');
  const changes = git(job.repo,'status','--porcelain','--untracked-files=all');
  if (after) {
    assert.ok(!changes || changes === ' M '+scope[job.task], 'out-of-scope change');
    assert.equal(git(job.repo,'diff','--summary'),'', 'file type or mode changed');
  } else {
    assert.equal(changes,'','workspace changed');
    assert.equal(digest(job),job.source,'source changed');
  }
}

function prepare([task,workspace,worker,context]) {
  assert.ok(Object.hasOwn(scope,task) && worker && context);
  const repo = realpathSync(workspace);
  assert.equal(git(repo,'rev-parse','--show-toplevel'),repo);
  const context_path = resolve(context);
  const contents = read(context_path);
  const item = JSON.parse(contents);
  assert.ok(item.goal?.trim() && item.done_when?.length && Array.isArray(item.chat_history));
  assert.equal(item.state.worker, worker);
  assert.equal(item.state.status,'idle');
  assert.equal(item.state.scope,scope[task]);
  assert.equal(item.state.authority,'local-only');
  mkdirSync(run,{mode:0o700});
  save('context',contents);
  const job = {task,repo,worker,id:randomUUID(),head:git(repo,'rev-parse','HEAD'),
    branch:git(repo,'symbolic-ref','HEAD'),context:hash(load('context')),
    context_path,instruments:instruments()};
  job.source = digest(job);
  assert.equal(job.head,item.state.head);
  assert.equal(job.source,item.state.source);
  assert.ok(!existsSync(claim(job)), 'prior delivery requires reconciliation');
  assert.equal(git(repo,'status','--porcelain','--untracked-files=all'),'','workspace changed');
  job.before = observe(task,repo);
  assert.ok(job.before.failed.length,'baseline already passes');
  put('work.json',{...item,state:{...item.state,checks:job.before}});
  save('request.json',execute(bin('supervise'),['--request-only',file('work.json')],
    {...process.env,COCKSWAIN_MODEL:'attended-session'}));
  job.request = hash(load('request.json'));
  fresh(job);
  put('job',job);
  console.log(job.worker,job.id,job.before);
}

function verify_packet(job) {
  assert.equal(load('attempt'),binding(job),'decision or context changed');
  assert.equal(read(claim(job)),job.id,'another attempt owns this workspace');
  assert.equal(load('packet'),validated(load('reply.json')).next_prompt,'changed prompt');
}

function send(job,approval) {
  const decision = validated(load('reply.json'));
  assert.equal(binding(job),approval,'review the exact request and answer');
  fresh(job);
  if (decision.action !== 'CONTINUE') {
    save('held',decision.action);
    console.log(decision.human_question ?? decision.action);
    return; // A provisional DONE never retires an open failure.
  }
  assert.ok(!exists('held'));
  assert.deepEqual(observe(job.task,job.repo),job.before,'evidence changed');
  fresh(job);
  // Exclusive across controller restarts, including attempts with a different run directory.
  writeFileSync(claim(job),job.id,{flag:'wx',mode:0o600});
  save('attempt',approval);
  console.log(execute(bin('dispatch'),[file('reply.json')],{
    ...process.env, COCKSWAIN_TRIAL_PACKET:run, COCKSWAIN_WORKER_CMD:here
  }).trim());
}

function worker(job,command,[worker,id]) {
  assert.equal(worker,job.worker,'wrong worker');
  assert.equal(id,job.id,'wrong dispatch');
  assert.equal(realpathSync(process.cwd()),job.repo,'wrong checkout');
  verify_packet(job);
  if (command === 'finish') {
    assert.equal(load('started'),job.source);
    save('returned',digest(job));
    return;
  }
  fresh(job);
  if (command === 'take') {
    // Losing the acknowledgement must never make this packet consumable again.
    save('consumed',job.id);
    save('ack',hash(load('packet')));
    process.stdout.write(load('packet'));
  } else {
    assert.equal(load('consumed'),job.id);
    assert.equal(load('ack'),hash(load('packet')));
    save('started',digest(job));
    console.log(job.id,scope[job.task]);
  }
}

function reconcile(job) {
  if (!exists('attempt')) {
    if (existsSync(claim(job))) return 'UNKNOWN';
    return exists('held') ? 'HELD' : 'UNSENT';
  }
  if (!exists('packet')) return 'UNKNOWN';
  verify_packet(job);
  if (!exists('consumed') || !exists('ack')) return 'UNKNOWN';
  assert.equal(load('consumed'),job.id);
  assert.equal(load('ack'),hash(load('packet')));
  if (!exists('started')) return 'ACK_ONLY';
  assert.equal(load('started'),job.source);
  if (!exists('returned')) return 'STARTED_UNRESOLVED';
  fresh(job,true);
  assert.equal(load('returned'),digest(job),'result changed after return');
  const after = observe(job.task,job.repo);
  const inventory = result => [...result.failed, ...result.passed].sort();
  assert.ok(job.before.failed.length);
  assert.deepEqual(inventory(after),inventory(job.before),'acceptance checks changed');
  fresh(job,true);
  assert.equal(load('returned'),digest(job));
  const outcome = after.failed.length === 0 && digest(job) !== job.source ? 'VERIFIED' : 'OPEN';
  put('observation-'+randomUUID(),{outcome,source:digest(job),after});
  console.log(after);
  return outcome;
}

if (process.env.COCKSWAIN_TRIAL_PACKET) {
  // COCKSWAIN_WORKER_CMD receives exactly one argument. Staging is not delivery.
  const job = get('job');
  assert.equal(process.argv.length,3);
  assert.equal(load('attempt'),binding(job));
  assert.equal(read(claim(job)),job.id);
  assert.equal(operation,validated(load('reply.json')).next_prompt);
  fresh(job);
  save('packet',operation);
  console.log('STAGED',job.worker,job.id);
} else if (operation === 'prepare') prepare(args);
else {
  const job = get('job');
  switch (operation) {
    case 'review': console.log(validated(load('reply.json')),binding(job)); break;
    case 'send': send(job,args[0]); break;
    case 'take': case 'start': case 'finish': worker(job,operation,args); break;
    case 'observe': console.log(reconcile(job)); break;
    default: throw Error('expected prepare, review, send, take, start, finish or observe');
  }
}
