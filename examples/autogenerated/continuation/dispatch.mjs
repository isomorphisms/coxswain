#!/usr/bin/env node
// The existing test-dispatch contract. A successful child exit says nothing about progress.
import { readFileSync } from 'node:fs';
import { execFileSync, spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { realpathSync } from 'node:fs';

const schema = fileURLToPath(new URL('../../../schemas/supervisor-result.jq', import.meta.url));

export function validated(raw) {
  return JSON.parse(execFileSync('jq', ['-ecs', '-f', schema], { input: raw, encoding: 'utf8' }));
}

function dispatch() {
  if (process.argv.length !== 3) throw Error('usage: cockswain-dispatch RESULT');
  const decision = validated(readFileSync(process.argv[2]));
  if (decision.action === 'HUMAN') return console.log(decision.human_question);
  if (decision.action !== 'CONTINUE') return console.log(decision.action);
  const worker = process.env.COCKSWAIN_WORKER_CMD;
  if (!worker) throw Error('missing COCKSWAIN_WORKER_CMD');
  const result = spawnSync(worker, [decision.next_prompt], { stdio: 'inherit', shell: false });
  if (result.error) throw result.error;
  process.exitCode = result.status ?? 1;
}

if (pathToFileURL(realpathSync(process.argv[1])).href === import.meta.url) dispatch();
