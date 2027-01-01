import assert from 'node:assert/strict';
import test from 'node:test';
import { execFileSync } from 'node:child_process';
import { mkdtempSync, mkdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { header, inventory, supervise } from '../watch/blackball-teachers.mjs';

const intro = id => ({ id, display: 'Teacher ' + id, entries: [] });
const work = (id, locator = 'p. 1') => ({ ...intro(id), entries: [{ id: 'course' }],
  evidence: new Map([['work', { profile: id, id: 'work', credit: 'Author', locator,
    url: 'https://example.org/book', note: 'Chapter on gardens', reviewed: '2025-01-01' }]]) });
const page = id => 'Published page for ' + id;
const scan = (profiles, tsv, read = page) => inventory({ profiles, unattributed: [] }, read, tsv);
const receipt = (teacher, result = 'CHECKED', date = '2025-01-02') =>
  [teacher.id, teacher.fingerprint, result, date, 'Independent reader', 'https://example.org/book',
    'ch. 1', 'Verified attribution and wording on p. 1', teacher.records ? 'work' : '-'].join('\t');
const table = (...rows) => [header, ...rows].join('\n') + '\n';

test('statement-only teachers and sourced work have different next steps', () => {
  const data = scan([intro('ada'), work('bob')]);
  assert.deepEqual(data.teachers.map(t => t.stage), ['PROFILE', 'CHECK']);
  const result = supervise(data, 'head');
  assert.equal(result.action, 'CONTINUE');
  assert.match(result.next_prompt, /check .*bob.*Research .*ada/);
  assert.throws(() => scan([intro('ada')], table(receipt(data.teachers[0]))), /introduction only/);
});

test('a review covers one version of one profile, including evidence beyond the rendered page', () => {
  const profiles = [work('ada'), work('bob')];
  const tsv = table(...scan(profiles).teachers.map(t => receipt(t)));
  const done = supervise(scan(profiles, tsv), 'head');
  assert.equal(done.action, 'DONE');
  assert.equal(done.next_prompt, null);
  assert.deepEqual(done.evidence_gaps, []);
  const stages = input => input.teachers.map(t => t.stage);
  assert.deepEqual(stages(scan([...profiles, intro('cy')], tsv)), ['CHECKED', 'CHECKED', 'PROFILE']);
  assert.deepEqual(stages(scan([work('ada', 'p. 2'), work('bob')], tsv)), ['CHECK', 'CHECKED']);
  const changed = work('bob');
  changed.entries[0].term = 'Spring 2025';
  assert.deepEqual(stages(scan([work('ada'), changed], tsv)), ['CHECKED', 'CHECK']);
  assert.deepEqual(stages(scan(profiles, tsv, id => id === 'bob' ? 'rewritten' : page(id))), ['CHECKED', 'CHECK']);
  assert.deepEqual(stages(scan([intro('ada'), work('bob')], tsv)), ['PROFILE', 'CHECKED']);
});

test('blocked work and revisions remain visible while new people get a turn', () => {
  const profiles = [intro('ada'), work('bob'), intro('cy'), work('deb')];
  const [a, b] = scan(profiles).teachers;
  const data = scan(profiles, table(receipt(a, 'BLOCKED'), receipt(b, 'REVISE', '2025-01-01')));
  const result = supervise(data, 'head');
  assert.deepEqual(result.evidence_gaps, ['BLOCKED ada', 'REVISE bob', 'PROFILE cy', 'CHECK deb']);
  assert.match(result.next_prompt, /deb.*cy.*Revisit .*bob/);
  assert.equal(supervise(scan([profiles[0]], table(receipt(a, 'BLOCKED'))), 'head').action, 'CONTINUE');
});

test('uncertain instructor credit stays separate from the teacher population', () => {
  const profiles = [work('ada')];
  const tsv = table(receipt(scan(profiles).teachers[0]));
  const report = status => supervise(inventory({ profiles, unattributed: [{ id: 'doc' }],
    reviews: [{ document: 'doc', status }] }, page, tsv), 'head');
  assert.deepEqual(report('lead').evidence_gaps, ['CREDIT doc lead']);
  assert.equal(report('open').action, 'CONTINUE');
  assert.equal(report('general').action, 'DONE');
  assert.match(report('general').rationale, /1 general/);
});

test('a duplicate general review cannot silently retire a pending instructor lead', () => {
  const profiles = [work('ada')];
  const tsv = table(receipt(scan(profiles).teachers[0]));
  for (const order of [['lead', 'general'], ['general', 'lead']]) {
    assert.throws(() => inventory({ profiles, unattributed: [{ id: 'doc' }],
      reviews: order.map(status => ({ document: 'doc', status })) }, page, tsv),
    /Duplicate instructor review/);
  }
});

test('malformed or orphan checks and bad catalog inputs fail closed', () => {
  const ada = work('ada');
  const row = receipt(scan([ada]).teachers[0]);
  for (const invalid of ['', 'wrong header', table(row, row), table(row.replace('ada', 'cy')),
    table(row.replace('CHECKED', 'ok')), table(row.replace('2025-01-02', '2025-02-30')),
    table(row.replace('https:', 'file:')), table(row.replace('/book', '/other')),
    table(row.replace('2025-01-02', '2024-12-31')), table(row.replace('Independent reader', 'unknown')),
    table(row.replace('work', 'other')), table(row.split('\t').slice(0, 7).join('\t'))]) {
    assert.throws(() => scan([ada], invalid));
  }
  assert.throws(() => scan([]));
  assert.throws(() => scan([ada, ada]));
  assert.throws(() => scan([intro('../ada')]));
  assert.throws(() => scan([work('ada', '')]));
  assert.throws(() => scan([ada], undefined, () => ''));
});

test('a receipt for one work cannot cover two, even with the correct page fingerprint', () => {
  const ada = work('ada');
  ada.evidence.set('second', { ...ada.evidence.get('work'), id: 'second' });
  const row = receipt(scan([ada]).teachers[0]);
  assert.throws(() => scan([ada], table(row)), /Incomplete review/);
  assert.equal(scan([ada], table(row + ' second')).teachers[0].stage, 'CHECKED');
});

test('changed records and rotating credit searches get turns alongside new and blocked work', () => {
  const profiles = ['a', 'b', 'c', 'd', 'z'].map(id => work(id));
  const old = scan([intro('stuck'), work('z', 'old')]).teachers;
  const data = inventory({ profiles: [...profiles, intro('stuck')],
    unattributed: [{ id: 'doc1' }, { id: 'doc2' }] }, page,
    table(receipt(old[0], 'BLOCKED'), receipt(old[1])));
  assert.match(supervise(data, 'head', 0).next_prompt, /a, b, z.*stuck.*doc1/);
  assert.match(supervise(data, 'head', 1).next_prompt, /doc2/);
});

test('CLI checks a committed catalog from another directory and rejects dirty or stale profiles', t => {
  const root = mkdtempSync(join(tmpdir(), 'teacher-watch-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const dir = join(root, 'education/teaching/professors');
  mkdirSync(join(dir, 'by-name'), { recursive: true });
  const write = (name, value) => writeFileSync(join(dir, name), value);
  write('catalog.mjs', 'export const profiles = ' + JSON.stringify([intro('ada')]) + ', unattributed = [];');
  write('build.mjs', 'console.log("checked");');
  write('by-name/ada.md', page('ada'));
  const git = (...args) => execFileSync('git', ['-C', root, ...args]);
  const commit = () => {
    git('add', 'education');
    git('-c', 'user.name=Test', '-c', 'user.email=test@example.org', 'commit', '-qm', 'fixture');
  };
  git('init', '-q');
  commit();
  const cli = fileURLToPath(new URL('../watch/blackball-teachers.mjs', import.meta.url));
  const run = (...args) => execFileSync(process.execPath, [cli, root, ...args],
    { cwd: tmpdir(), encoding: 'utf8', stdio: 'pipe' });
  assert.deepEqual(JSON.parse(run()).evidence_gaps, ['PROFILE ada']);
  assert.match(run('--tsv'), /\nada\tTeacher ada\t0\t0\tPROFILE\t[a-f0-9]{64}\t\t[a-f0-9]+\n$/);
  write('build.mjs', 'process.exit(1)');
  assert.throws(run, /clean, committed/);
  commit();
  assert.throws(run, /build.mjs/);
});
