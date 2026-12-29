// Run with node public-history.mjs [checkout]. Only aggregate counts leave the test.
import { execFileSync } from 'node:child_process';
import { mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { isDeepStrictEqual } from 'node:util';

const repo = resolve(process.argv[2] ?? fileURLToPath(new URL('../../../', import.meta.url)));
const text = path => readFileSync(path, 'utf8');
const scratch = mkdtempSync(join(tmpdir(), 'coxswain-public-history-'));
try {
  const corpus = 'corpus/chat-history';
  const records = [];
  for (const name of readdirSync(join(repo, corpus)).filter(n => n.endsWith('.txt')).sort()) {
    const file = join(corpus, name);
    const blocks = text(join(repo, file)).split(/^record: /m).slice(1);
    if (!blocks.length) throw new Error(`No records in ${file}`);
    for (const block of blocks) {
      const match = /^(\d+)\n([\s\S]*?)^---\n([\s\S]*?)\n===$/m.exec(block);
      const role = match?.[2].match(/^role: (user|assistant)$/m)?.[1];
      if (!role) throw new Error(`Malformed record in ${file}`);
      const [, record, , content] = match;
      const id = 'record-' + records.length;
      records.push({ id, file, record, role, content });
      writeFileSync(join(scratch, id + '.case'), [
        'expected_with_history\tCONTINUE',
        'goal\tCheck the public history round trip.',
        'state\tComparison pending.',
        'done_when\tThe decoded role and content match.',
        `history_record\t${file}\t${record}\n`
      ].join('\n'));
    }
  }

  const extracted = join(scratch, 'extracted');
  execFileSync(join(repo, 'bin/cockswain-corpus-cases'), [scratch, extracted]);
  const history = [], cases = [];
  for (const { id, file, record, role, content } of records) {
    const item = JSON.parse(text(join(extracted, id + '.json')));
    if (!isDeepStrictEqual(item.source.history.records, [{ file, record }]) ||
        !isDeepStrictEqual(item.chat_history, [{ role, content }])) {
      throw new Error(`Extraction mismatch in ${file} record ${record}`);
    }
    history.push({ id, chat_history: item.chat_history });
    const { goal, state, done_when, expected_action } = item;
    cases.push({ case_id: id, conversation_id: id, goal, state, done_when, expected_action });
  }
  const normalized = join(scratch, 'normalized.json');
  const spec = join(scratch, 'spec.json');
  const out = join(scratch, 'out');
  writeFileSync(normalized, JSON.stringify(history));
  writeFileSync(spec, JSON.stringify({ cases }));
  execFileSync(join(repo, 'bin/cockswain-recent-cases'), ['build', normalized, spec, out], { stdio: 'pipe' });

  const counts = { total: records.length, invalid: 0, changed: 0, exact: 0 };
  for (const { id, role, content } of records) {
    let result;
    try { result = JSON.parse(text(join(out, id + '.json'))); }
    catch (error) {
      if (!(error instanceof SyntaxError) && error.code !== 'ENOENT') throw error;
      counts.invalid++;
      continue;
    }
    if (isDeepStrictEqual(result?.chat_history, [{ role, content }])) counts.exact++;
    else counts.changed++;
  }
  console.log(JSON.stringify(counts));
  if (counts.invalid || counts.changed) process.exitCode = 1;
} finally {
  rmSync(scratch, { recursive: true, force: true });
}
