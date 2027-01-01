// Use Blackball's own identity resolution and page checks. Run on trusted checkouts only.
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const nonempty = value => typeof value === 'string' && value.trim() && !/[\t\r\n]/.test(value);
const source_url = value => URL.canParse(value) && /^https?:$/.test(new URL(value).protocol);
export const header = 'profile\tfingerprint\tresult\tchecked_on\treviewer\tsource\tlocator\tfinding\tevidence_ids';
const valid_date = date => /^\d{4}-\d{2}-\d{2}$/.test(date) && Number.isFinite(Date.parse(date)) &&
  new Date(date).toISOString().startsWith(date) && date <= new Date().toISOString().slice(0, 10);

function read_checks(tsv) {
  const checks = new Map();
  if (tsv === undefined) return checks;
  const [columns, ...lines] = tsv.replace(/\r?\n$/, '').split(/\r?\n/);
  assert.equal(columns, header, 'Unexpected profile-checks.tsv header');
  for (const line of lines) {
    const values = line.split('\t');
    assert(values.length === 9 && values.every(nonempty), 'Incomplete check');
    const [id, fingerprint, result, date, reviewer, source, locator, finding, ids] = values;
    for (const field of [reviewer, locator, finding]) {
      assert(!/^(?:unknown|n\/a|todo|tbd|none|[-?.]+)$/i.test(field.trim()), 'Placeholder in check for ' + id);
    }
    assert(!checks.has(id), 'Duplicate check for ' + id);
    assert(/^[a-f0-9]{64}$/.test(fingerprint), 'Invalid fingerprint for ' + id);
    assert(['CHECKED', 'REVISE', 'BLOCKED'].includes(result), 'Invalid result for ' + id);
    assert(valid_date(date), 'Invalid check date for ' + id);
    assert(source_url(source), 'Missing source URL for ' + id);
    checks.set(id, { fingerprint, result, date, source, ids: ids.split(' ') });
  }
  return checks;
}

export function inventory({ profiles, unattributed, reviews = [] }, read_page, tsv) {
  assert(Array.isArray(profiles) && profiles.length && Array.isArray(unattributed), 'Missing roster');
  const checks = read_checks(tsv);
  const seen = new Set();
  const teachers = profiles.map(p => {
    assert(/^[a-z0-9]+(-[a-z0-9]+)*$/.test(p.id) && nonempty(p.id) && nonempty(p.display) &&
      Array.isArray(p.entries) && !seen.has(p.id), 'Invalid or duplicate profile ' + p.id);
    seen.add(p.id);
    const page = read_page(p.id);
    assert(page.trim(), 'Empty profile ' + p.id);
    assert(p.evidence === undefined || p.evidence instanceof Map, 'Unknown evidence format');
    const evidence = p.evidence ? [...p.evidence.values()] : [];
    for (const row of evidence) {
      assert(row.profile === p.id && source_url(row.url) && valid_date(row.reviewed) && [row.id, row.credit, row.locator,
        row.note].every(nonempty), 'Incomplete evidence for ' + p.id);
    }
    // Include course and statement data even when a detail isn't printed. The
    // evidence Map needs explicit expansion or JSON.stringify would drop it.
    const fingerprint = createHash('sha256').update(page).update('\0')
      .update(JSON.stringify({ ...p, evidence })).digest('hex');
    const last = checks.get(p.id);
    checks.delete(p.id);
    let stage = evidence.length ? 'CHECK' : 'PROFILE';
    if (last?.fingerprint === fingerprint) {
      if (last.result === 'CHECKED') {
        assert(evidence.length, 'Checked introduction only ' + p.id);
        assert(evidence.every(row => row.reviewed <= last.date), 'Check predates evidence for ' + p.id);
        assert(evidence.some(row => row.url === last.source), 'Unrelated review source for ' + p.id);
        assert.deepEqual(last.ids.sort(), evidence.map(row => row.id).sort(), 'Incomplete review for ' + p.id);
      }
      stage = last.result;
    }
    return { id: p.id, name: p.display, courses: p.entries.length, records: evidence.length,
      stage, fingerprint, attempted: last?.date ?? '' };
  });
  assert(!checks.size, 'Review orphan checks for ' + [...checks.keys()].join(', '));
  const status = new Map(reviews.map(r => [r.document, r.status]));
  assert.equal(status.size, reviews.length, 'Duplicate instructor review');
  const documents = unattributed.map(c => {
    assert(nonempty(c.id), 'Missing uncredited document ID');
    return { id: c.id, status: status.get(c.id) ?? 'unreviewed' };
  });
  assert(new Set(documents.map(d => d.id)).size === documents.length, 'Duplicate document ID');
  return { teachers, documents };
}

export function supervise({ teachers, documents }, revision, day = Math.floor(Date.now() / 86400000)) {
  const at = stage => teachers.filter(t => t.stage === stage);
  const pending = teachers.filter(t => t.stage !== 'CHECKED');
  // Reserve capacity for both writing and verification. Revisit the oldest retries
  // even while new teachers keep arriving. Never check this pass's own additions.
  const oldest = (a, b) => a.attempted.localeCompare(b.attempted) || a.id.localeCompare(b.id);
  function batch(stage) {
    const queue = at(stage).sort(oldest);
    const changed = queue.find(t => t.attempted);
    if (changed && queue.indexOf(changed) >= 3) queue[2] = changed;
    return queue.slice(0, 3).map(t => t.id);
  }
  const check = batch('CHECK');
  const write = batch('PROFILE');
  const retry = [...at('REVISE'), ...at('BLOCKED')].sort(oldest).slice(0, 1).map(t => t.id);
  const gaps = pending.map(t => t.stage + ' ' + t.id);
  const unknown = documents.filter(d => d.status !== 'general').sort((a, b) => a.id.localeCompare(b.id));
  const prompts = [];
  if (check.length) prompts.push('Independently check existing profiles against original sources and record findings for ' + check.join(', '));
  if (write.length) prompts.push('Research and link primary evidence, works and organizations for ' + write.join(', '));
  if (retry.length) prompts.push('Revisit the recorded finding for ' + retry[0]);
  if (unknown.length) prompts.push('Investigate instructor credit for ' +
    unknown[day % unknown.length].id + '. Keep uncertain identities unresolved');
  for (const doc of unknown) gaps.push('CREDIT ' + doc.id + ' ' + doc.status);
  return {
    action: gaps.length ? 'CONTINUE' : 'DONE',
    rationale: [revision, teachers.length + ' named teachers', at('PROFILE').length + ' need profiles',
      at('CHECK').length + ' need checking', at('REVISE').length + ' need changes',
      at('BLOCKED').length + ' blocked', at('CHECKED').length + ' checked',
      documents.length + ' uncredited documents (' + (documents.length - unknown.length) + ' general)'].join(', '),
    next_prompt: prompts.length ? prompts.join('. ') + '. Follow docs/blackball-teachers.md.' : null,
    human_question: null, evidence_gaps: gaps
  };
}

async function main(root, option, ...extra) {
  assert(root && (!option || option === '--tsv') && !extra.length,
    'Usage: node watch/blackball-teachers.mjs BLACKBALL_CHECKOUT [--tsv]');
  root = resolve(root);
  const git = (...args) => execFileSync('git', args, { cwd: root, encoding: 'utf8' }).trim();
  function clean_revision() {
    assert(!git('status', '--porcelain', '--untracked-files=all', '--', 'education'),
      'Use a clean, committed education tree');
    return git('rev-parse', 'HEAD');
  }
  const revision = clean_revision();
  const dir = join(root, 'education/teaching/professors');
  execFileSync(process.execPath, [join(dir, 'build.mjs'), '--check'], { cwd: root });
  const catalog = await import(pathToFileURL(join(dir, 'catalog.mjs')));
  const file = join(dir, 'profile-checks.tsv');
  const data = inventory(catalog, id => readFileSync(join(dir, 'by-name', id + '.md'), 'utf8'),
    existsSync(file) ? readFileSync(file, 'utf8') : undefined);
  assert.equal(clean_revision(), revision, 'Blackball checkout changed during supervision');
  if (option === '--tsv') {
    console.log('profile\tname\tcourses\twork_records\tstage\tfingerprint\tlast_attempt\trevision');
    for (const t of data.teachers) console.log([t.id, t.name, t.courses, t.records, t.stage,
      t.fingerprint, t.attempted, revision].join('\t'));
  } else {
    console.log(JSON.stringify(supervise(data, revision), null, 2));
  }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) await main(...process.argv.slice(2));
