/**
 * Build Team 14's two-slide, three-minute talk from committed result tables.
 * Optional presentation authoring utility; the Python analysis is independent.
 * Requires the Codex bundled presentation runtime. Set RUNTIME_NODE_MODULES,
 * PRESENTATIONS_SKILL_DIR, and RUNTIME_PYTHON from workspace dependencies.
 * Usage: node src/build_live_slides.mjs /absolute/path/to/new-build-directory
 * Review the rendered slides before copying the PPTX and notes to presentations/.
 */
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import assert from 'node:assert/strict';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const BUILD = path.resolve(process.argv[2] || '');
if (!process.argv[2]) throw new Error('Supply a new build directory.');
const runtimeModules = process.env.RUNTIME_NODE_MODULES;
const skillDir = process.env.PRESENTATIONS_SKILL_DIR;
const python = process.env.RUNTIME_PYTHON;
if (!runtimeModules || !skillDir || !python) throw new Error('Set the three runtime variables documented above.');
const { Presentation, PresentationFile, FileBlob } = await import(pathToFileURL(path.join(runtimeModules, '@oai/artifact-tool/dist/artifact_tool.mjs')));
const { resolvePresentationFont, applyPresentationChartFont, makeSpeakerNotesParagraphs, finalizePresentation } = await import(pathToFileURL(path.join(skillDir, 'container_tools/artifact_tool_utils.mjs')));
const { defineLayoutSlot, fillLayoutSlot, addSlideNumber } = await import(pathToFileURL(path.join(skillDir, 'container_tools/native_layout_slots.mjs')));

// These generated CSVs contain simple unquoted fields.
async function readResult(name) {
  const [header, ...lines] = (await fs.readFile(path.join(ROOT, 'results', name + '.csv'), 'utf8')).trim().split(/\r?\n/);
  const keys = header.split(',');
  return lines.map(line => {
    const values = line.split(',');
    assert.equal(values.length, keys.length);
    return Object.fromEntries(keys.map((key, i) => [key, values[i]]));
  });
}
const summary = JSON.parse(await fs.readFile(path.join(ROOT, 'results/summary.json'), 'utf8'));
const scores = await readResult('out_of_sample');
const comparisons = await readResult('loss_comparisons');
assert.equal(summary.months, 312);
assert.equal(summary.sample_start, '2000-01');
assert.equal(summary.sample_end, '2025-12');
assert.equal(summary.evaluation_months, 132);
const models = ['CAPM', 'FF3', 'FF5'];
const means = models.map(model => {
  const rows = scores.filter(row => row.model === model);
  assert.equal(rows.length, 10);
  const mean = rows.reduce((sum, row) => sum + Number(row.rmse), 0) / rows.length;
  assert(Math.abs(mean - summary.mean_industry_rmse[model]) < 1e-12);
  return mean;
});
const gain = 100 * (1 - means[2] / means[1]);
const comparison = industry => comparisons.find(row => row.industry === industry && row.comparison === 'FF3');
const nondurables = Number(comparison('NoDur').rmse_reduction_pct);
const energy = Number(comparison('Enrgy').rmse_reduction_pct);
assert(nondurables > 0 && energy < 0);
const includeZero = comparisons.filter(row => row.comparison === 'FF3' && Number(row.low) <= 0 && Number(row.high) >= 0).length;
assert.equal(includeZero, 8);

const font = resolvePresentationFont();
const C = { bg: '#FAF8F3', ink: '#183139', muted: '#53686C', teal: '#1B6A72', rust: '#9A3847', gold: '#CC9B4C', grid: '#D9D8D0' };
const deck = Presentation.create({ slideSize: { width: 1280, height: 720 } });
const master = deck.masters.add('Beyond Beta');
const layout = deck.layouts.add('Three-minute talk');
layout.setParentLayoutId(master.id);
const style = (size, more = {}) => ({ typeface: font, fontSize: `${size}pt`, color: C.ink, insets: 0, verticalAlignment: 'top', autoFit: 'none', ...more });
const titleSlot = defineLayoutSlot(layout, { name: 'Title', type: 'title', index: 0, position: { left: 64, top: 70, width: 1152, height: 60 }, style: style(32, { bold: true }) });
const subtitleSlot = defineLayoutSlot(layout, { name: 'Subtitle', type: 'subtitle', index: 1, position: { left: 64, top: 139, width: 1152, height: 43 }, style: style(19, { color: C.muted }) });
const sourceSlot = defineLayoutSlot(layout, { name: 'Source', type: 'body', index: 2, position: { left: 64, top: 669, width: 1080, height: 26 }, style: style(10, { italic: true, color: C.muted }) });
addSlideNumber(master, { position: { left: 1182, top: 669, width: 34, height: 26 }, style: style(10, { alignment: 'right', color: C.muted }) });

function text(slide, name, value, x, y, width, height, size = 20, more = {}) {
  const s = slide.shapes.add({ name, geometry: 'textbox', position: { left: x, top: y, width, height }, fill: 'none', line: { style: 'solid', fill: 'none', width: 0 } });
  s.text = value;
  s.text.style = style(size, more);
  return s;
}
function page(title, subtitle, source) {
  assert(!title.endsWith('.') && !subtitle.endsWith('.'));
  const s = deck.slides.add({ layoutId: layout.id });
  s.background.fill = C.bg;
  fillLayoutSlot(s, titleSlot, title);
  fillLayoutSlot(s, subtitleSlot, subtitle);
  fillLayoutSlot(s, sourceSlot, source);
  text(s, 'Team attribution', 'Beyond Beta, Team 14     Arya Desai, Ayush Mehrotra, Mridul Iyer', 64, 27, 1152, 26, 12, { color: C.muted });
  return s;
}

const one = page('Do extra factors explain industry returns?', 'A richer model should earn its added complexity', 'Source: Kenneth French Data Library, 10 Industry Portfolios and Fama–French factors. September 2026 vintage.');
text(one, 'Panel heading data', 'Data', 64, 220, 495, 40, 21, { bold: true });
text(one, 'Industry count', '10 US industry portfolios', 64, 272, 495, 48, 26, { bold: true });
text(one, 'Sample dates', '312 monthly observations\nJanuary 2000–December 2025', 64, 332, 495, 70, 20);
text(one, 'Response definition', 'Outcome: industry return minus\nthe risk-free return', 64, 409, 495, 67, 19);
text(one, 'Panel heading models', 'Models', 640, 220, 576, 40, 21, { bold: true });
for (const [i, label, description] of [
  [0, 'CAPM', 'Market'],
  [1, 'FF3', 'Market + size + value'],
  [2, 'FF5', 'Adds profitability + investment'],
]) {
  text(one, `Model ${label}`, label, 640, 278 + i * 63, 105, 40, 22, { bold: true, color: C.teal });
  text(one, `Model description ${label}`, description, 769, 280 + i * 63, 447, 55, 20);
}
one.shapes.add({ name: 'Timing explanation background', geometry: 'rect', position: { left: 64, top: 510, width: 1152, height: 126 }, fill: C.teal, line: { style: 'solid', fill: 'none', width: 0 } });
text(one, 'Panel heading timing', 'Estimate with earlier months. Evaluate with the target month’s factors', 87, 531, 1106, 39, 21, { bold: true, color: '#FFFFFF' });
text(one, 'Information timing', '2015–2025 evaluation measures explanation after the month ends.\nForecasting requires information available beforehand.', 87, 573, 1106, 55, 17, { color: '#FFFFFF' });

const two = page('FF5’s extra factors bring a modest gain', 'Conditional evaluation, 2015–2025. Lower error is better', 'Source: Beyond Beta analysis of Kenneth French data. Bars average ten industry RMSEs. September 2026 vintage.');
text(two, 'Panel heading chart', 'Mean industry RMSE (percentage points)', 64, 215, 730, 38, 19, { bold: true });
const chart = two.charts.add('bar', {
  position: { left: 64, top: 268, width: 730, height: 321 },
  categories: models,
  series: [{ name: 'Mean industry RMSE (percentage points)', values: means.map(value => Number(value.toFixed(3))), valuesFormatCode: '0.000', points: [{ idx: 0, fill: C.rust }, { idx: 1, fill: C.gold }, { idx: 2, fill: C.teal }] }],
  barOptions: { direction: 'column', grouping: 'clustered', gapWidth: 100 },
  hasLegend: false,
  chartFill: C.bg, plotAreaFill: C.bg,
  chartLine: { style: 'solid', fill: 'none', width: 0 },
  plotAreaLine: { style: 'solid', fill: 'none', width: 0 },
  xAxis: { textStyle: { fontSize: '19pt', color: C.ink }, line: { style: 'solid', fill: C.grid, width: 1 } },
  yAxis: { min: 0, max: 4.2, majorUnit: 1, numberFormatCode: '0', textStyle: { fontSize: '15pt', color: C.muted }, majorGridlines: { style: 'solid', fill: C.grid, width: 1 }, line: { style: 'solid', fill: 'none', width: 0 } },
  dataLabels: { showValue: true, showLegendKey: false, showCategoryName: false, showSeriesName: false, showPercent: false, showBubbleSize: false, position: 'outEnd', numberFormatCode: '0.000', numberFormatSourceLinked: false, textStyle: { fontSize: '20pt', bold: true, color: C.ink } },
});
applyPresentationChartFont(chart, { fontFamily: font });
text(two, 'Average relative reduction', `${gain.toFixed(1)}%`, 855, 217, 361, 99, 57, { bold: true, color: C.teal });
text(two, 'Average reduction meaning', 'lower average RMSE\nthan FF3', 855, 323, 361, 81, 23);
text(two, 'Panel heading variation', 'Gains vary by industry', 855, 437, 361, 39, 20, { bold: true });
text(two, 'Industry examples', `Nondurables: ${nondurables.toFixed(1)}% lower\nEnergy: ${Math.abs(energy).toFixed(1)}% higher`, 855, 485, 361, 75, 19);
text(two, 'Uncertainty qualification', 'Most industry improvement intervals include zero.', 64, 615, 1152, 37, 20, { color: C.rust, bold: true });

const cuesOne = [
  '00:00–00:30 | Question and motivation. We are Team 14, Beyond Beta. We asked whether adding financial factors gives a meaningful improvement in explaining industry returns. Industries move with the market, but technology, energy, and utilities can have different exposures. A richer regression may describe those differences. The question is whether its added complexity produces a useful improvement when we evaluate later months.',
  '00:30–01:30 | Data and modeling choice. We use ten US value-weighted industry portfolios from the Kenneth French Data Library. The sample runs from January 2000 to December 2025, giving 312 months per industry. Our response is each industry return minus the risk-free return. We fit separate regressions: CAPM uses the market factor, FF3 adds size and value, and FF5 also includes profitability and investment. Our key choice is chronological evaluation. We start with 2000 through 2014, then update the coefficients using earlier observations for each month through 2025. We insert the target month’s realized factors, so we measure how well past estimates explain later returns after those factors become known. This does not establish a forecast available at the start of that month.',
];
const cuesTwo = [
  `01:30–03:00 | Result and interpretation. The bars show the average of ten industry root mean squared errors, in monthly percentage points. Lower is better. CAPM averages ${means[0].toFixed(3)}, FF3 averages ${means[1].toFixed(3)}, and FF5 averages ${means[2].toFixed(3)}. The extra step from FF3 to FF5 reduces this average by about ${gain.toFixed(1)} percent. That is a relative reduction in error, rather than a ${gain.toFixed(1)} percentage-point change in returns. The benefit also varies across industries. Nondurables improves by ${nondurables.toFixed(1)} percent, while Energy’s error increases by ${Math.abs(energy).toFixed(1)} percent. We compared errors for the same months using a block bootstrap to account for temporal dependence. Eight of the ten improvement intervals include zero under our main specification, and additional sensitivity checks show that the conclusions depend on block length. Our main lesson is that extra factors add some explanatory information, but the average benefit beyond FF3 is small and uncertain across industries. Because the calculation uses realized factors from the return month, it does not establish trading or forecasting performance.`,
];
const sourcesOne = [
  'Kenneth French Data Library: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html. Archived ZIPs in data/raw/, September 2026 vintage, retrieved November 27, 2026.',
  'Project sources: src/analyze.py, results/summary.json, and data/processed/monthly.csv. CAPM uses the FF5 market series. Published FF3 and FF5 have different SMB definitions. The full study also includes FF3_common for a controlled nested comparison.',
  'Fama and French (1993), https://doi.org/10.1016/0304-405X(93)90023-5; Fama and French (2015), https://doi.org/10.1016/j.jfineco.2014.10.010. The revised data vintage is not a point-in-time backtest.',
];
const sourcesTwo = [
  'Chart: results/out_of_sample.csv, arithmetic mean of ten rmse rows for each of CAPM, FF3, and FF5. This is the mean industry RMSE, not pooled RMSE. Chart and embedded workbook values are rounded to three decimals. The relative improvement uses unrounded means.',
  `Relative improvement = 100 × (1 − ${means[2]} / ${means[1]}) = ${gain}%. Industry examples and pointwise 95% intervals: results/loss_comparisons.csv, comparison FF3. Main bootstrap: 12-month circular blocks, 2,000 replications, seed 2026. The intervals compare mean squared errors, not the average RMSE shown in the bars, and are unadjusted across industries.`,
  'Block-length sensitivity: AI_USAGE.md, December 1, 2026 review. Exploratory 10,000-replication checks at 6, 12, and 24 months have not yet entered the main pipeline. Both nondurables and shops intervals include zero with six-month blocks. No trimmed-sample HAC significance finding is used in this talk.',
  'AI assistance: Codex assisted with analysis, numerical checks, figures, and writing. Arya confirmed the team checks recorded in AI_USAGE.md. Full results and limitations: docs/index.html.',
];
one.speakerNotes.text = makeSpeakerNotesParagraphs({ cues: cuesOne, sources: sourcesOne });
two.speakerNotes.text = makeSpeakerNotesParagraphs({ cues: cuesTwo, sources: sourcesTwo });
assert.equal(deck.slides.items.length, 2);

await fs.mkdir(path.join(BUILD, 'draft'), { recursive: true });
await fs.mkdir(path.join(BUILD, 'final'), { recursive: true });
const candidatePath = path.join(BUILD, 'draft/team-14.pptx');
const finalPath = path.join(BUILD, 'final/Team_14_Three_Minute_Presentation.pptx');
await (await PresentationFile.exportPptx(deck)).save(candidatePath);
await finalizePresentation({
  workspaceDir: BUILD, candidatePath, finalPath,
  pythonExecutable: python,
  integrityValidatorPath: path.join(skillDir, 'container_tools/inspect_presentation_package_integrity.py'),
  layoutValidatorPath: path.join(skillDir, 'container_tools/inspect_presentation_layout_geometry.py'),
  requestedSlideCount: 2, explicitTotalSlideCount: 2,
  requiredNativeTableOwnerSlides: [], requiredNativeChartOwnerSlides: [2],
  materializeLiteralChartWorkbooks: true,
  chartSources: { 'ppt/slides/charts/chart1.xml': 'Beyond Beta, results/out_of_sample.csv. Arithmetic mean of ten industry RMSEs for each model over 2015–2025, rounded to three decimals. Units: monthly percentage points. Kenneth French Data Library, September 2026 vintage.' },
  layoutArgs: ['--expected-slide-size-emu', '12192000,6858000', '--validate-bullet-geometry'],
  fontPolicy: { basis: 'design', families: [font] },
  verifyArtifactToolImport: true,
  receiptPath: path.join(BUILD, 'draft/validation.json'),
});

// Render the saved, finalized file rather than just the in-memory candidate.
const saved = await PresentationFile.importPptx(await FileBlob.load(finalPath));
for (const [i, slide] of saved.slides.items.entries()) {
  const png = await saved.export({ slide, format: 'png', scale: 1.5 });
  await fs.writeFile(path.join(BUILD, `slide-${i + 1}.png`), new Uint8Array(await png.arrayBuffer()));
}
const notes = `BEYOND BETA, TEAM 14\nTHREE-MINUTE LIVE PRESENTATION\n\nSlide 1: 00:00–01:30\n\n${cuesOne.join('\n\n')}\n\nSlide 2: 01:30–03:00\n\n${cuesTwo.join('\n\n')}\n\nRehearse with a timer, including any speaker handoffs. These are target allocations, not a guarantee of spoken duration.\n\nSOURCES AND TECHNICAL NOTES\n${[...sourcesOne, ...sourcesTwo].join('\n\n')}\n`;
await fs.writeFile(path.join(BUILD, 'final/speaker-notes-3.txt'), notes);
console.log(JSON.stringify({ finalPath, font, means, relativeImprovementPercent: gain, previewDirectory: BUILD, notesWords: [...cuesOne, ...cuesTwo].join(' ').split(/\s+/).length }, null, 2));
