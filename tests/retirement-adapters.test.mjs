// The controller executes the programs directly. Running them through an
// explicit interpreter masks a missing executable bit or a bad entrypoint.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';

const bin = join(dirname(fileURLToPath(import.meta.url)), '..', 'bin');
const read = path => readFileSync(path, 'utf8');
const digest = data => createHash('sha256').update(data).digest('hex');
const table = data => Object.fromEntries(data.trimEnd().split('\n').map(line => line.split('\t')));

test('disabled writes remain visible across a restart with multiple READY entries', t => {
  const root = mkdtempSync(join(tmpdir(), 'retirement-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const write = (path, data, options) => {
    mkdirSync(dirname(join(root, path)), { recursive: true });
    writeFileSync(join(root, path), data, options);
  };
  const head = 'a'.repeat(40);
  const registry = join(root, 'registry.tsv');
  write('registry.tsv', 'repository\tpolicy\n');
  // Only the upstream account service is simulated. There is no write transport.
  write('merge/collect-account.sh', `#!/usr/bin/env node
const { appendFileSync, cpSync } = require("node:fs");
const [, , owner, registry, output] = process.argv;
if (owner !== "example" || registry !== process.env.COCKSWAIN_POLICY_REGISTRY) process.exit(1);
appendFileSync(process.env.AICI_ROOT + "/calls", "collect\\n");
cpSync(process.env.AICI_ROOT + "/fixture", output, { recursive: true });
`, {mode: 0o755});
  let rows = 'repository\tpr\tresult\n';
  for (const n of [2, 1]) {
    rows += `example/repo\t${n}\tREADY\n`;
    const dir = 'fixture/managed/example-repo-' + n;
    write(dir + '/pr.tsv', `schema\taici-pr-observation-v1\nrepository\texample/repo\npr\t${n}\nhead_sha\t${head}\n`);
    write(dir + '/authorization.tsv', 'schema\taici-merge-authorization-observation-v1\nstate\tvalid\n' +
      `head_sha\t${head}\nauthority_kind\ttask-context\nscope_state\tsame\nreceipt_ref\ttest-${n}\naction\trefresh-authorization\n`);
  }
  const unmanaged = 'repository\tpr\ttitle\treason\n';
  write('fixture/managed/results.tsv', rows);
  write('fixture/unmanaged.tsv', unmanaged);
  write('fixture/collection.tsv', 'schema\taici-account-collection-v2\nstatus\tCOMPLETE\n' +
    'scope\towner-authored-visible-repositories\nowner\texample\nexpected_prs\t2\ndiscovered_prs\t2\n' +
    `managed_sha256\t${digest(rows)}\nunmanaged_sha256\t${digest(unmanaged)}\n`);
  const run = join(root, 'run');
  const env = { PATH: process.env.PATH, AICI_ROOT: root, COCKSWAIN_ACCOUNT_OWNER: 'example',
    COCKSWAIN_POLICY_REGISTRY: registry, COCKSWAIN_ALLOW_MERGE: 'no',
    COCKSWAIN_RETIREMENT_COLLECT_CMD: join(bin, 'cockswain-collect-account'),
    COCKSWAIN_RETIREMENT_ACTION_CMD: join(bin, 'cockswain-action-live') };
  const start = () => table(execFileSync(join(bin, 'cockswain-retirement-loop'), ['--apply', run],
    {cwd: root, env, encoding: 'utf8'}));
  const first = start();
  assert.equal(first.state, 'BLOCKED');
  assert.equal(first.actions_attempted, '1');
  assert.equal(read(join(root, 'calls')), 'collect\ncollect\n');
  const receipt = read(join(run, 'actions/1.tsv'));
  const saved = table(receipt);
  assert.equal(saved.write_status, 'FAILED');
  assert.equal(saved.error_class, 'WRITE_DISABLED');
  assert.equal(saved.pr, '1');
  assert.equal(saved.expected_head, head);
  const resumed = start();
  assert.equal(resumed.state, 'BLOCKED');
  assert.equal(resumed.actions_attempted, '0');
  assert.equal(read(join(root, 'calls')), 'collect\ncollect\ncollect\n');
  assert.equal(read(join(run, 'actions/1.tsv')), receipt);
  assert.equal(existsSync(join(run, 'actions/2.tsv')), false);
  // A fresh account can still contain an observation for the preceding head.
  const request = join(root, 'request.tsv');
  write('request.tsv', 'schema\tcockswain-retirement-action-request-v1\nrepository\texample/repo\n' +
    `pr\t1\nexpected_head\t${head}\naction\tmerge\nauthority_kind\ttask-context\nauthority_receipt_ref\ttest-1\n`);
  const direct = () => table(execFileSync(env.COCKSWAIN_RETIREMENT_ACTION_CMD, [request],
    {cwd: root, env, encoding: 'utf8'}));
  assert.equal(direct().error_class, 'WRITE_DISABLED');
  const original = read(request);
  write('request.tsv', original.replace(head, 'c'.repeat(40)));
  assert.equal(direct().error_class, 'STALE_REQUEST');
  write('request.tsv', original);
  const auth = 'fixture/managed/example-repo-1/authorization.tsv';
  write(auth, read(join(root, auth)).replace(head, 'b'.repeat(40)));
  const fresh = direct();
  assert.equal(fresh.error_class, 'REAUTHORIZATION_REQUIRED');
  assert.equal(fresh.result, 'NOT_APPLIED');
  write(auth, read(join(root, auth)).replace('b'.repeat(40), head));
  write('fixture/managed/results.tsv', rows.replace('2\tREADY', '3\tREADY'));
  assert.equal(direct().error_class, 'REAUTHORIZATION_REQUIRED');
});
