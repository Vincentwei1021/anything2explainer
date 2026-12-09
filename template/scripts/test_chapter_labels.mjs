import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
import {test} from 'node:test';
import ts from 'typescript';

// Load the pure TypeScript helper without requiring a TypeScript-aware Node version.
const source = await readFile(new URL('../src/common/textfit.ts', import.meta.url), 'utf8');
const {outputText} = ts.transpileModule(source, {
  compilerOptions: {module: ts.ModuleKind.ESNext, target: ts.ScriptTarget.ES2022},
});
const {fitChapterLabel, textW} = await import(`data:text/javascript,${encodeURIComponent(outputText)}`);

test('a wide chapter keeps its full title at the default size', () => {
  assert.deepEqual(fitChapterLabel('评估指标体系', '指标', 200), {text: '评估指标体系', fontSize: 24});
});

test('a full title that fits at the minimum size is preserved', () => {
  assert.deepEqual(fitChapterLabel('评估指标体系', '指标', 132), {text: '评估指标体系', fontSize: 17});
});

test('a 20-second chapter in a six-minute video uses the short label', () => {
  const width = Math.round(1280 * 20 / 360);
  const label = fitChapterLabel('评估指标体系', '指标', width);
  assert.deepEqual(label, {text: '指标', fontSize: 20.5});
  assert.ok(textW(label.text, label.fontSize) <= width - 30);
});

test('a chapter that cannot fit a readable label has no text', () => {
  assert.equal(fitChapterLabel('评估指标体系', undefined, 71), null);
  assert.equal(fitChapterLabel('评估指标体系', '指标', 63), null);
  assert.equal(fitChapterLabel('评估指标体系', '指标', 30), null);
});
