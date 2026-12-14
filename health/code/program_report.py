"""Render a portable, self-contained training plan."""

import json
from datetime import timedelta
from html import escape
from secrets import randbelow, token_hex

from cardio_program import CARDIO_RECOVERY_GUIDE, CARDIO_SESSION_GUIDE


ROLE_LABELS = {"main": "Main lift", "main_aux": "Main accessory", "aux": "Accessory"}

STYLES = """
:root {
  color-scheme: light;
  --paper: hsl(var(--hue) 25% 96%);
  --surface: #fff;
  --ink: hsl(var(--hue) 23% 13%);
  --muted: hsl(var(--hue) 12% 34%);
  --line: hsl(var(--hue) 15% 85%);
  --brand: hsl(var(--hue) 45% 25%);
  --wash: hsl(var(--hue) 36% 93%);
  --accent: hsl(var(--accent-hue) 57% 89%);
  --accent-ink: hsl(var(--accent-hue) 56% 20%);
  --radius: 16px;
  --shadow: 0 12px 32px hsl(var(--hue) 22% 12% / .06);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}
* { box-sizing: border-box; }
html { scroll-padding-top: calc(6.5rem + env(safe-area-inset-top, 0px)); }
body {
  margin: 0; background: var(--paper); color: var(--ink); line-height: 1.5;
  padding: env(safe-area-inset-top, 0px) env(safe-area-inset-right, 0px)
           env(safe-area-inset-bottom, 0px) env(safe-area-inset-left, 0px);
}
a { color: var(--brand); }
:focus-visible { outline: 3px solid var(--brand); outline-offset: 3px; }
[hidden] { display: none !important; }
.container { width: min(100% - 2.5rem, 67rem); margin-inline: auto; }
.skip-link { position: absolute; top: .5rem; left: -100vw; z-index: 10; background: white; padding: .65rem; }
.skip-link:focus { left: .5rem; }
.topbar { border-bottom: 1px solid var(--line); }
.topbar .container { min-height: 3.4rem; display: flex; align-items: center; justify-content: space-between; gap: .65rem 1rem; }
.wordmark { color: var(--ink); font-weight: 800; letter-spacing: -.03em; text-decoration: none; }
.utility { display: flex; flex-wrap: wrap; gap: .35rem 1.15rem; font-size: .85rem; }
.utility a { text-decoration-thickness: 1px; text-underline-offset: .2em; }
.hero {
  margin-block: 1.75rem 1rem; padding: clamp(1.4rem, 5vw, 3.25rem);
  display: grid; grid-template-columns: minmax(0, 1.4fr) minmax(14rem, .7fr);
  align-items: end; gap: 2rem;
  color: #fff; border-radius: calc(var(--radius) + 6px);
  background: radial-gradient(ellipse at top right, hsl(var(--hue) 43% 27%), transparent 70%),
              hsl(var(--hue) 37% 17%);
}
.eyebrow { margin: 0 0 .55rem; font-size: .76rem; font-weight: 760; letter-spacing: .12em; text-transform: uppercase; }
.hero .eyebrow { color: hsl(var(--hue) 45% 89%); }
h1, h2, h3, p { margin-top: 0; }
h1 { font-size: clamp(2.35rem, 6vw, 4.4rem); font-weight: 820; letter-spacing: -.065em; line-height: 1; margin-bottom: .85rem; }
.hero-date { margin: 0; color: hsl(var(--hue) 26% 89%); }
.meta { display: grid; grid-template-columns: 1fr 1fr; gap: .8rem; margin: 0; }
.meta div { padding: .75rem 0 0; border-top: 1px solid hsl(var(--hue) 40% 95% / .4); }
.meta dt { color: hsl(var(--hue) 26% 89%); font-size: .83rem; }
.meta dd { margin: .1rem 0 0; font-size: 1.2rem; font-weight: 730; }
.week-nav {
  position: sticky; z-index: 5; top: env(safe-area-inset-top, 0px); padding: .6rem 0; background: var(--paper);
}
.week-picker, .mobile-label { display: none; }
.week-nav ol { display: grid; grid-template-columns: repeat(9, 1fr); gap: .35rem; list-style: none; padding: 0; margin: 0; }
.week-nav a {
  display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: .27rem;
  min-height: 2.65rem; padding: .35rem .2rem; border: 1px solid var(--line); border-radius: 9px;
  background: var(--surface); color: var(--ink); font-size: .84rem; font-weight: 690; text-decoration: none;
}
.week-nav li:nth-last-child(2) a { background: var(--wash); }
.week-nav li:last-child a { background: var(--accent); color: var(--accent-ink); }
.week-nav a:hover { border-color: var(--brand); }
.week-nav a[aria-current="true"] { background: var(--brand); color: white; border-color: var(--brand); }
.week-nav .short { display: none; }
.week-nav a.complete::after { content: "✓"; }
.plan-panel {
  margin: .55rem 0 1rem; padding: clamp(.9rem, 2.5vw, 1.5rem);
  border: 1px solid var(--line); border-radius: var(--radius); background: var(--surface); box-shadow: var(--shadow);
}
.week { margin-block: 1.3rem 2.2rem; }
.week-heading { display: flex; align-items: end; justify-content: space-between; gap: .5rem 1.25rem; margin-bottom: 1rem; }
.week-heading .eyebrow { color: var(--brand); }
.week-heading h2 { font-size: clamp(1.75rem, 4vw, 2.6rem); letter-spacing: -.045em; line-height: 1.1; margin-bottom: .3rem; }
.week-heading p { color: var(--muted); margin-bottom: 0; }
.week-count { white-space: nowrap; font-size: .86rem; font-variant-numeric: tabular-nums; }
.week-note { margin: 0 0 1rem; padding: .75rem 1rem; background: var(--wash); border-radius: 9px; }
.assessment .week-note { background: var(--accent); color: var(--accent-ink); }
.session {
  margin-block: .75rem; overflow: hidden; border: 1px solid var(--line);
  background: var(--surface); border-radius: var(--radius);
}
.session-head {
  display: flex; align-items: center; justify-content: space-between; gap: .4rem 1rem; flex-wrap: wrap;
  padding: .72rem 1rem; background: var(--wash); border-bottom: 1px solid var(--line);
}
.run .session-head { background: var(--accent); color: var(--accent-ink); }
.session-title { display: flex; flex-wrap: wrap; align-items: baseline; gap: .2rem .8rem; }
.session-title time { font-size: .8rem; font-weight: 650; color: var(--muted); }
.session h3 { font-size: 1.13rem; line-height: 1.2; letter-spacing: -.015em; margin: 0; }
.check { display: inline-flex; min-height: 2.1rem; gap: .4rem; align-items: center; cursor: pointer; font-size: .8rem; font-weight: 640; }
.check input { margin: 0; width: 1rem; height: 1rem; accent-color: var(--brand); }
.session-body { padding: .8rem 1rem; }
.session-body p:last-child { margin-bottom: 0; }
table { border-collapse: collapse; width: 100%; text-align: left; }
th, td { padding: .65rem 1rem; border-bottom: 1px solid var(--line); vertical-align: top; }
thead th { color: var(--muted); font-size: .78rem; font-weight: 710; }
tbody tr:last-child > * { border-bottom: 0; }
tbody th { font-size: .93rem; font-weight: 740; }
.exercise-role, .load-note { display: block; font-size: .76rem; color: var(--muted); margin-top: .1rem; font-weight: 520; }
.load { font-size: 1.06rem; font-weight: 760; }
.lift-table :where(td:not(:last-child)) { white-space: nowrap; }
.lift-table td, .progress-table td { font-variant-numeric: tabular-nums; font-size: .89rem; }
.progress-table td { white-space: nowrap; }
.week-links { display: flex; justify-content: space-between; gap: 1rem; margin-top: 1rem; font-size: .9rem; }
.week-links a { min-height: 2.5rem; display: inline-flex; align-items: center; font-weight: 690; }
.week-links .next-week { margin-left: auto; }
.guide-list { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: .4rem; margin: 0 0 .8rem; }
.guide-list div { padding: .7rem; border-radius: 9px; background: var(--wash); }
.guide-list dt { font-weight: 720; }
.guide-list dd { margin: .1rem 0 0; color: var(--muted); font-size: .87rem; }
summary { cursor: pointer; font-weight: 760; color: var(--brand); }
summary + p, summary + .table-scroll, summary + div { margin-top: .8rem; }
.guide-body > p { margin-bottom: .65rem; }
.guide-body > p:last-child { margin-bottom: 0; }
.table-scroll { overflow: auto; }
.progress-table { min-width: 33rem; }
details summary { min-height: 2rem; align-content: center; }
.extras { margin-block: 2rem 3rem; }
.extras h2 { margin-bottom: .35rem; font-size: 1.45rem; letter-spacing: -.03em; }
.extras p, .save-status { color: var(--muted); font-size: .88rem; }
.extras table th, .extras table td { padding-inline: .6rem; }
#nutrition {
  margin-top: 1rem; padding: clamp(.9rem, 2.5vw, 1.5rem);
  border: 1px solid var(--line); border-radius: var(--radius);
  background: var(--surface); box-shadow: var(--shadow);
}
.nutrition-metrics {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(8rem, 1fr)); gap: .45rem;
  margin: 0;
}
.nutrition-metrics > div { border-radius: 9px; padding: .6rem .75rem; background: var(--wash); }
.nutrition-metrics dt { font-size: .82rem; color: var(--muted); }
.nutrition-metrics dd { margin: 0; font-weight: 720; }
label[for="plan-notes"] { font-size: .9rem; font-weight: 700; display: block; margin-bottom: .32rem; }
textarea, .actual-set input, .run-log input, .run-log select {
  font: inherit; padding: .52rem .65rem; border: 1px solid var(--line); border-radius: 8px;
  color: var(--ink); background: var(--surface);
}
textarea { display: block; width: 100%; min-height: 7rem; resize: vertical; }
.save-status { display: block; margin-top: .45rem; min-height: 1.35rem; }
.actual-set {
  display: grid; grid-template-columns: repeat(2, minmax(3.4rem, 4.4rem)); gap: .36rem;
}
.actual-set label, .run-log label { display: block; color: var(--muted); font-size: .75rem; }
.actual-set-title {
  grid-column: 1 / -1; margin-bottom: -.15rem; font-size: .75rem; font-weight: 670;
  color: var(--ink);
}
.additional-sets .actual-set {
  margin-top: .5rem; padding-top: .5rem; border-top: 1px solid var(--line);
}
.add-benchmark-set, .remove-benchmark-set {
  background: none; border: 0; color: var(--brand); padding: .35rem 0;
  font: inherit; font-size: .76rem; text-decoration: underline; cursor: pointer;
}
.remove-benchmark-set { grid-column: 1 / -1; justify-self: start; }
.assessment-progress {
  display: block; margin: -.3rem 0 1rem; color: var(--brand); font-size: .91rem; font-weight: 690;
}
.assessment-logged { color: var(--brand); font-weight: 690; }
.actual-set input, .run-log input, .run-log select {
  margin-top: .18rem; width: 100%; padding: .3rem .4rem; min-height: 2rem;
}
.lift-table td.actual-cell { vertical-align: middle; }
.run-log {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(7rem, 1fr)); gap: .55rem;
  padding: .75rem 1rem; margin: 0; min-width: 0;
  border: 0; border-top: 1px solid var(--line);
}
.run-log legend { font-size: .85rem; font-weight: 720; padding: 0 .25rem; margin-left: .75rem; }
.run-pace { display: block; margin-inline: 1rem; min-height: 1.3rem; color: var(--muted); font-size: .82rem; }
.actions { display: flex; flex-wrap: wrap; gap: .5rem; margin-bottom: .65rem; }
.actions button {
  min-height: 2.55rem; padding: .45rem .8rem; border: 1px solid var(--brand); border-radius: 8px;
  background: var(--brand); color: white; cursor: pointer; font: inherit; font-weight: 670;
}
.actions button:first-child { background: white; color: var(--brand); }
.actions button:hover { box-shadow: inset 0 0 0 1px currentColor; }
#next-block-text { min-height: 14rem; margin-top: .35rem; font: .86rem ui-monospace, monospace; }
#next-block-review label { font-size: .9rem; font-weight: 700; display: block; }
#rebuild-next-block {
  margin: .55rem 0; padding: .25rem 0; background: none; border: 0; color: var(--brand);
  font: inherit; font-size: .85rem; text-decoration: underline; text-underline-offset: .15em; cursor: pointer;
}
.prior-log td { overflow-wrap: anywhere; }
@media screen and (max-width: 43rem) {
  .container { width: min(100% - 1.5rem, 67rem); }
  .topbar .container { align-items: start; padding-block: .65rem; }
  .utility { justify-content: end; }
  .hero { grid-template-columns: 1fr; gap: 1.3rem; margin-top: 1rem; }
  .week-nav .short { display: inline; }
  .week-nav .long { display: none; }
  .week-nav a { font-size: .78rem; }
  .week-heading { align-items: start; flex-direction: column; }
  .week-heading h2 { margin-bottom: .2rem; }
  .lift-table th, .lift-table td { padding: .52rem .55rem; }
  .session-head, .session-body, .run-log { padding-inline: .65rem; }
  .actual-set input, .run-log input, .run-log select, textarea, #next-block-text {
    min-width: 0; min-height: 2.75rem; font-size: max(16px, 1rem);
  }
  textarea { min-height: 7rem; }
  #next-block-text { min-height: 12rem; }
}
@media screen and (max-width: 36rem) {
  html { scroll-padding-top: calc(1rem + env(safe-area-inset-top, 0px)); }
  html.week-picker-ready { scroll-padding-top: calc(4.5rem + env(safe-area-inset-top, 0px)); }
  .topbar .container { flex-direction: column; gap: .2rem; padding-block: .35rem; }
  .utility { justify-content: start; gap: 0 .8rem; }
  .utility a, .wordmark { display: inline-flex; min-height: 2.75rem; align-items: center; }
  .hero { padding: 1rem; gap: 1rem; margin-top: .75rem; overflow-wrap: anywhere; }
  .hero h1 { font-size: clamp(1.9rem, 8vw, 2.6rem); }
  .meta { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: .55rem .75rem; }
  .meta div { padding-top: .45rem; }
  .meta dd { font-size: 1.05rem; }
  .week-nav { position: static; padding-block: .45rem; }
  .week-nav ol { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .week-nav li:last-child .long { display: inline; }
  .week-nav li:last-child .short { display: none; }
  .week-picker-ready .week-nav { position: sticky; }
  .week-picker-ready .week-nav ol { display: none; }
  .week-picker-ready .week-picker {
    display: grid; grid-template-columns: auto minmax(0, 1fr); align-items: center;
    gap: .65rem; color: var(--brand); font-size: .86rem; font-weight: 700;
  }
  .week-picker select {
    width: 100%; min-width: 0; padding: .35rem .55rem; border: 1px solid var(--brand);
    border-radius: 8px; color: var(--ink); background: var(--surface); font: inherit; font-size: max(16px, 1rem);
  }
  .week-picker select, .week-nav a, .week-links a, details summary, .check,
  .add-benchmark-set, .remove-benchmark-set, .actions button, #rebuild-next-block { min-height: 2.75rem; }
  .session-head { display: grid; grid-template-columns: minmax(0, 1fr) auto; gap: .45rem; }
  .session-title { align-items: start; flex-direction: column; overflow-wrap: anywhere; }
  .check { border: 1px solid var(--line); border-radius: 8px; padding-inline: .5rem; background: var(--surface); }
  .check input { width: 1.125rem; height: 1.125rem; }
  .guide-list { grid-template-columns: 1fr; }
  .guide-list div { display: flex; align-items: baseline; flex-wrap: wrap; column-gap: .6rem; }
  .lift-table, .progress-table, .prior-log,
  .lift-table tbody, .progress-table tbody, .prior-log tbody { display: block; min-width: 0; }
  :is(.lift-table, .progress-table, .prior-log) thead {
    position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%);
  }
  :is(.lift-table, .progress-table, .prior-log) tbody tr {
    display: grid; gap: .35rem .55rem; padding: .65rem; border-bottom: 1px solid var(--line);
  }
  :is(.lift-table, .progress-table, .prior-log) tbody tr:last-child { border-bottom: 0; }
  .lift-table tbody tr { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .progress-table tbody tr, .prior-log tbody tr { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  :is(.lift-table, .progress-table, .prior-log) [scope="row"] { grid-column: 1 / -1; font-size: 1rem; }
  .prior-log [scope="row"] { grid-row: 1; }
  :is(.lift-table, .progress-table, .prior-log) tr > :is(th, td) {
    border: 0; padding: 0; min-width: 0; white-space: normal; overflow-wrap: anywhere;
  }
  .lift-table td.actual-cell {
    grid-column: 1 / -1; padding: .55rem; border-radius: 8px; background: var(--wash);
  }
  .actual-set, .run-log, .nutrition-metrics { grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .run-log { align-items: end; }
  .add-benchmark-set, .remove-benchmark-set {
    padding-inline: .65rem; border: 1px solid var(--brand); border-radius: 8px;
    background: var(--surface); text-decoration: none; font-weight: 670;
  }
  .add-benchmark-set { margin-top: .45rem; }
  .mobile-label { display: block; font-size: .75rem; color: var(--muted); }
  .actions { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); }
  .actions button { padding-inline: .4rem; font-size: .9rem; }
  #create-next-block { grid-column: 1 / -1; }
}
@media print {
  :root { --paper: white; --line: #aab; --ink: black; }
  @page { margin: 14mm; }
  body { background: white; font-size: 10pt; }
  .container { width: 100%; }
  .topbar, .week-nav, .week-links, .check, .week-count, .save-status, .skip-link,
  .add-benchmark-set, .remove-benchmark-set, #next-block { display: none !important; }
  .hero { background: none; color: black; border: 1px solid var(--line); margin-top: 0; padding: .75rem 1rem; }
  .hero .eyebrow, .hero-date, .meta dt { color: black; }
  h1 { font-size: 24pt; }
  .week[hidden] { display: block !important; }
  .session, .week-heading { break-inside: avoid; }
  .week { break-before: page; }
  .week:first-child { break-before: auto; }
  .plan-panel { box-shadow: none; }
  details::details-content { content-visibility: visible; }
}
"""

SCRIPT = r"""
const root = document.querySelector('main');
const weeks = Array.from(document.querySelectorAll('.week'));
const links = Array.from(document.querySelectorAll('.week-nav a'));
const weekPicker = document.querySelector('#week-picker');
const storageKey = root.dataset.storageKey;
const weekStorageKey = `${storageKey}:last-week`;
let data = {};

try {
  const saved = JSON.parse(localStorage.getItem(storageKey));
  if (saved && typeof saved === 'object' && !Array.isArray(saved)) data = saved;
} catch { /* The HTML file remains usable when browser storage is unavailable. */ }

const status = document.querySelector('.save-status');
function save() {
  try {
    localStorage.setItem(storageKey, JSON.stringify(data));
    status.textContent = 'Saved in this browser.';
  } catch {
    status.textContent = 'Browser storage is unavailable. Changes last until this page is closed.';
  }
}

function showWeek(index, scroll = false) {
  const selected = weeks[index];
  weeks.forEach((week, i) => { week.hidden = i !== index; });
  links.forEach((link, i) => {
    if (i === index) link.setAttribute('aria-current', 'true');
    else link.removeAttribute('aria-current');
  });
  weekPicker.value = selected.id;
  try {
    localStorage.setItem(weekStorageKey, selected.id);
  } catch { /* Week navigation also works without browser storage. */ }
  if (scroll) {
    selected.querySelector('h2').focus({preventScroll: true});
    selected.scrollIntoView();
  }
}

function hashWeek() {
  return weeks.findIndex(week => '#' + week.id === location.hash);
}

function openLinkedPanel() {
  document.querySelectorAll('details[id]').forEach(panel => {
    if ('#' + panel.id === location.hash) panel.open = true;
  });
}

const today = new Date();
const todayDate = Date.UTC(today.getFullYear(), today.getMonth(), today.getDate());
const datedWeek = Math.floor((todayDate - Date.parse(root.dataset.start)) / 604800000);
const defaultWeek = Math.min(Math.max(datedWeek, 0), weeks.length - 1);
let homeWeek = defaultWeek;
try {
  const lastWeek = localStorage.getItem(weekStorageKey);
  const remembered = weeks.findIndex(week => week.id === lastWeek);
  if (remembered >= 0) homeWeek = remembered;
} catch { /* Start on the calendar week if browser storage is unavailable. */ }
const initialWeek = hashWeek();
document.documentElement.classList.add('week-picker-ready');
weekPicker.addEventListener('change', () => { location.hash = weekPicker.value; });
showWeek(initialWeek >= 0 ? initialWeek : homeWeek, initialWeek >= 0);
openLinkedPanel();
window.addEventListener('hashchange', () => {
  const index = hashWeek();
  if (index >= 0) showWeek(index, true);
  else if (!location.hash) showWeek(homeWeek);
  openLinkedPanel();
});

weeks.forEach((week, index) => {
  const checks = Array.from(week.querySelectorAll('input[type="checkbox"]'));
  const summary = week.querySelector('.week-count');
  function updateCount() {
    const done = checks.filter(check => check.checked).length;
    summary.textContent = checks.length ? `${done} of ${checks.length} sessions complete` : '';
    links[index].classList.toggle('complete', done > 0 && done === checks.length);
  }
  checks.forEach(check => {
    check.checked = data[check.id] === true;
    check.addEventListener('change', () => {
      data[check.id] = check.checked;
      updateCount();
      save();
    });
  });
  updateCount();
});

function bindSavedField(field) {
  if (typeof data[field.id] === 'string') field.value = data[field.id];
  field.addEventListener('input', () => { data[field.id] = field.value; save(); });
}

document.querySelectorAll('[data-save-text]').forEach(bindSavedField);

function numberValue(text, minimum, maximum, whole = false) {
  if (text == null || String(text).trim() === '') return null;
  const value = Number(text);
  return Number.isFinite(value) && value >= minimum && value <= maximum &&
    (!whole || Number.isInteger(value)) ? value : null;
}

const config = JSON.parse(document.querySelector('#next-block-config').textContent);
const exportPanel = document.querySelector('#next-block');
const exportActions = document.querySelector('#next-block-actions');
const draft = document.querySelector('#next-block-text');
const review = document.querySelector('#next-block-review');
const reviewButton = document.querySelector('#review-next-block');
const copyButton = document.querySelector('#copy-next-block');
const createButton = document.querySelector('#create-next-block');
const rebuildButton = document.querySelector('#rebuild-next-block');
const exportStatus = document.querySelector('#next-block-status');
const draftSourceKey = draft.id + '-generated';
const nextPlanUrl = location.protocol === 'http:' && location.hostname === '127.0.0.1'
  ? exportPanel.dataset.nextPlanUrl : '';
const liftLogs = Array.from(document.querySelectorAll('[data-lift-log]'));
const runLogs = Array.from(document.querySelectorAll('[data-run-log]'));
const assessmentLogs = liftLogs.filter(record => Number(record.dataset.week) === config.test_week);
const assessmentProgress = document.querySelector('#assessment-progress');

function workSetObservation(set) {
  const load = numberValue(set.querySelector('[data-field="load"]').value, 0, Number.MAX_VALUE);
  const reps = numberValue(set.querySelector('[data-field="reps"]').value, 1, 999, true);
  if (load === null || reps === null) return null;
  return {
    text: load + ' ' + reps,
    canSetBaseline: reps <= 20 && (reps === 1 || Number.isFinite(load * (1 + reps / 30))),
  };
}

function updateAssessmentProgress() {
  if (!assessmentProgress) return;
  let complete = 0;
  assessmentLogs.forEach(record => {
    const logged = Array.from(record.querySelectorAll('[data-work-set]')).some(workSetObservation);
    record.querySelector('[data-assessment-logged]').hidden = !logged;
    if (logged) complete++;
  });
  assessmentProgress.textContent = complete + ' of ' + assessmentLogs.length + ' exercises logged';
  assessmentProgress.hidden = false;
}

function bindAssessmentSets(record) {
  const button = record.querySelector('[data-add-work-set]');
  const target = record.querySelector('[data-additional-sets]');
  const template = document.querySelector('#additional-work-set-template');
  const setsKey = record.id + '-additional-sets';
  const saved = data[setsKey];
  let numbers = Array.isArray(saved) ? saved.filter(number =>
    Number.isSafeInteger(number) && number >= 2
  ) : [];

  function renderSet(number) {
    const set = template.content.firstElementChild.cloneNode(true);
    set.dataset.workSet = number;
    set.querySelector('[data-work-set-title]').textContent = 'Set ' + number;
    set.setAttribute('aria-label', record.dataset.name + ' set ' + number);
    const fields = Array.from(set.querySelectorAll('[data-field]'));
    fields.forEach(field => {
      field.id = record.id + '-set-' + number + '-' + field.dataset.field;
      bindSavedField(field);
    });
    const remove = set.querySelector('[data-remove-work-set]');
    remove.setAttribute('aria-label', 'Remove ' + record.dataset.name + ' set ' + number);
    remove.addEventListener('click', () => {
      numbers = numbers.filter(value => value !== number);
      data[setsKey] = numbers;
      fields.forEach(field => { delete data[field.id]; });
      set.remove();
      save();
      updateAssessmentProgress();
      button.focus();
    });
    target.append(set);
    return fields[0];
  }

  numbers.forEach(renderSet);
  button.hidden = false;
  button.addEventListener('click', () => {
    const number = Math.max(1, ...numbers) + 1;
    numbers.push(number);
    data[setsKey] = numbers;
    const firstField = renderSet(number);
    save();
    firstField.focus();
  });
  record.addEventListener('input', updateAssessmentProgress);
}

assessmentLogs.forEach(bindAssessmentSets);
updateAssessmentProgress();

function runObservation(record) {
  const field = name => record.querySelector('[data-field="' + name + '"]').value;
  const minutes = numberValue(field('minutes'), 1 / 60, 600);
  if (minutes === null) return null;
  const miles = numberValue(field('miles'), 0, 100);
  const continuous = numberValue(field('continuous_minutes'), 0, minutes);
  if ((field('miles') && miles === null) || (field('continuous_minutes') && continuous === null)) return null;
  return {miles, minutes, continuous_minutes: continuous, effort: field('effort') || 'easy'};
}

function makeNextBlock() {
  const lines = [];
  const history = new Map();
  const current = new Map();
  const section = (name, entries) => {
    lines.push('[' + name + ']');
    for (const [key, value] of entries) {
      lines.push(key + ' = ' + String(value ?? '').replace(/\r?\n|\r/g, ' '));
    }
    lines.push('');
  };

  liftLogs.forEach(record => {
    const {key, date, week} = record.dataset;
    let primary = null;
    record.querySelectorAll('[data-work-set]').forEach(set => {
      const actual = workSetObservation(set);
      if (actual === null) return;
      const suffix = set.dataset.workSet === '1' ? '' : '.' + set.dataset.workSet;
      history.set(date + '.' + key + suffix, actual.text);
      if (primary === null && actual.canSetBaseline) primary = actual.text;
    });
    if (primary !== null && (Number(week) <= config.build_weeks || Number(week) === config.test_week)) {
      current.set(key, primary);
    }
  });

  let latestWeek = 0;
  let recentRuns = [];
  runLogs.forEach(record => {
    const observation = runObservation(record);
    if (!observation) return;
    const {date, week} = record.dataset;
    const {miles, minutes, continuous_minutes, effort} = observation;
    history.set(date + '.run', [miles ?? '-', minutes, continuous_minutes ?? '-', effort].join(' '));
    const number = Number(week);
    if (number >= config.test_week || number < latestWeek) return;
    if (number > latestWeek) {
      recentRuns = [];
      latestWeek = number;
    }
    recentRuns.push(observation);
  });
  const hardRuns = recentRuns.filter(run => run.effort === 'hard');
  const runBaseline = hardRuns.at(-1) || recentRuns.reduce(
    (best, run) => !best || run.minutes >= best.minutes ? run : best, null
  ) || config.running;

  section('plan', Object.entries(config.plan));
  section('adjustments', Object.entries(config.adjustments));
  section('lifts', Object.entries(config.lifts).map(([key, baseline]) => {
    const actual = current.get(key) || baseline.actual;
    return [key, actual && baseline.increment != null ? actual + ' ' + baseline.increment : actual];
  }));
  section('running', Object.entries(runBaseline));
  if (Object.keys(config.nutrition).length) section('nutrition', Object.entries(config.nutrition));
  if (history.size) section('log', Array.from(history).sort(
    ([first], [second]) => first.localeCompare(second, undefined, {numeric: true})
  ));
  lines.push('END TRAINING PLAN');
  return lines.join('\n') + '\n';
}

function blockText() {
  const value = draft.value.trimEnd();
  return value ? value + '\n' : '';
}

function editedDraft() {
  return Boolean(blockText() && draft.value !== data[draftSourceKey]);
}

function revealDraft() {
  review.hidden = false;
  createButton.hidden = !nextPlanUrl;
  rebuildButton.hidden = !editedDraft();
}

function sectionRange(lines, section) {
  const start = lines.findIndex(line => line.trim() === '[' + section + ']');
  if (start < 0) return null;
  const boundary = lines.findIndex((line, index) =>
    index > start && /^(?:\s*\[[^\]]+\]|END TRAINING PLAN)\s*$/.test(line));
  return [start, boundary < 0 ? lines.length : boundary];
}

function readSettings(lines, section) {
  const range = sectionRange(lines, section);
  const entries = new Map();
  if (!range) return entries;
  for (let index = range[0] + 1; index < range[1]; index++) {
    const match = lines[index].match(/^(\s*[^#;=\s]+\s*=)\s*(.*?)\s*$/);
    if (match) {
      const key = match[1].slice(0, -1).trim().toLowerCase();
      entries.set(key, {index, prefix: match[1], value: match[2]});
    }
  }
  return entries;
}

function mergedDraft(previous, updated) {
  const lines = draft.value.split(/\r?\n/);
  const before = previous.split('\n');
  const after = updated.split('\n');

  for (const section of ['lifts', 'running']) {
    const oldSettings = readSettings(before, section);
    const newSettings = readSettings(after, section);
    for (const [key, entry] of readSettings(lines, section)) {
      const oldValue = oldSettings.get(key)?.value;
      const newValue = newSettings.get(key)?.value;
      if (entry.value === oldValue && newValue != null && newValue !== oldValue) {
        lines[entry.index] = entry.prefix + ' ' + newValue;
      }
    }
  }

  const logSection = (source) => {
    const range = sectionRange(source, 'log');
    return range ? source.slice(...range) : [];
  };
  const newLog = logSection(after);
  if (logSection(before).join('\n') !== newLog.join('\n')) {
    const range = sectionRange(lines, 'log');
    const marker = lines.findIndex(line => line.trim() === 'END TRAINING PLAN');
    if (range) lines.splice(range[0], range[1] - range[0], ...newLog);
    else if (marker >= 0 && newLog.length) lines.splice(marker, 0, ...newLog);
  }
  return lines.join('\n');
}

function refreshDraft(force) {
  const generated = makeNextBlock();
  const previous = data[draftSourceKey];
  const next = force || !editedDraft() ? generated : (
    previous && previous !== generated ? mergedDraft(previous, generated) : draft.value
  );
  if (draft.value !== next || previous !== generated) {
    draft.value = next;
    data[draft.id] = next;
    data[draftSourceKey] = generated;
    save();
  }
}

function prepareDraft(force = false) {
  refreshDraft(force);
  revealDraft();
}

function reviewDraft(force = false) {
  prepareDraft(force);
  draft.focus();
  exportStatus.textContent = 'Review the block below. You can edit the plan settings before using it.';
}

exportActions.hidden = false;
if (draft.value) revealDraft();
draft.addEventListener('input', () => { rebuildButton.hidden = !editedDraft(); });
reviewButton.addEventListener('click', () => reviewDraft());
rebuildButton.addEventListener('click', () => reviewDraft(true));
copyButton.addEventListener('click', async () => {
  prepareDraft();
  try {
    await navigator.clipboard.writeText(blockText());
    exportStatus.textContent = 'Copied the next block.';
  } catch {
    draft.focus();
    draft.select();
    exportStatus.textContent = 'The block is selected. Use your device’s copy command to copy it.';
  }
});
createButton.addEventListener('click', async () => {
  if (!nextPlanUrl) return;
  prepareDraft();
  createButton.disabled = true;
  exportStatus.textContent = 'Creating your next plan…';
  try {
    const response = await fetch(nextPlanUrl, {
      method: 'POST',
      headers: {'Content-Type': 'text/plain; charset=utf-8'},
      body: blockText(),
    });
    const result = await response.json();
    if (!response.ok || !result.url) {
      exportStatus.textContent = result.error || 'The next plan could not be created.';
      return;
    }
    location.assign(result.url);
  } catch {
    exportStatus.textContent = 'The local generator is unavailable. You can still copy the block.';
  } finally {
    createButton.disabled = false;
  }
});

function showPace(record) {
  const observation = runObservation(record);
  const pace = record.querySelector('.run-pace');
  if (!observation?.miles) {
    pace.textContent = '';
    return;
  }
  const seconds = Math.round(observation.minutes * 60 / observation.miles);
  if (!Number.isFinite(seconds)) return;
  pace.textContent = 'Average pace including walks ' + Math.floor(seconds / 60) + ':' +
    String(seconds % 60).padStart(2, '0') + '/mi';
}

runLogs.forEach(record => {
  showPace(record);
  record.addEventListener('input', () => showPace(record));
});

let printPanels = [];
window.addEventListener('beforeprint', () => {
  printPanels = Array.from(document.querySelectorAll('details:not([open])'));
  printPanels.forEach(panel => { panel.open = true; });
});
window.addEventListener('afterprint', () => {
  printPanels.forEach(panel => { panel.open = false; });
});
"""


def _date_range(start, end):
    if start.year != end.year:
        return f"{start:%b} {start.day}, {start.year} – {end:%b} {end.day}, {end.year}"
    if start.month == end.month:
        return f"{start:%b} {start.day}–{end.day}, {end.year}"
    return f"{start:%b} {start.day} – {end:%b} {end.day}, {end.year}"


def _load(weight):
    return f"{weight:g} lb" if weight is not None else "—"


def _rest(seconds):
    minutes, remainder = divmod(seconds, 60)
    return f"{minutes}m {remainder}s" if minutes and remainder else (
        f"{minutes} min" if minutes else f"{seconds} sec"
    )


def _session_header(heading, day, checkbox_id):
    return f"""
      <header class="session-head">
        <div class="session-title">
          <h3>{escape(heading)}</h3>
          <time datetime="{day:%Y-%m-%d}">{day:%A}, {day:%b} {day.day}</time>
        </div>
        <label class="check" for="{checkbox_id}">
          <input type="checkbox" id="{checkbox_id}" aria-label="Mark {escape(heading)} on {day:%A}, {day:%b} {day.day} complete">
          Done
        </label>
      </header>"""


def _workout(exercises, week_index, title, day, checkbox_id):
    rows = []
    for row_number, exercise in enumerate(exercises):
        week = exercise["weeks"][week_index]
        if not week["sets"]:
            continue

        name = escape(exercise["name"])
        role = "Benchmark" if week.get("benchmark") else ROLE_LABELS[exercise["prescription_role"]]
        if week.get("check_only"):
            role = "Technique check"
        if exercise.get("replaces"):
            role += f" · replaces {escape(exercise['replaces'])}"
        if exercise.get("modified"):
            role += " · reduced load"
        weight = "Choose load" if week["weight"] is None else _load(week["weight"])
        reps = f"{week['sets']} × {week['reps']}"
        if exercise.get("per_side"):
            reps += '<span class="load-note">per side</span>'
        load_id = f"{checkbox_id}-{row_number}-load"
        reps_id = f"{checkbox_id}-{row_number}-reps"
        assess = week_index == len(exercise["weeks"]) - 1
        set_title = '<span class="actual-set-title">Set 1</span>' if assess else ""
        logged = '<span class="assessment-logged" data-assessment-logged hidden> · Logged</span>' if assess else ""
        additional = f'''
              <div class="additional-sets" data-additional-sets></div>
              <button class="add-benchmark-set" type="button" data-add-work-set hidden
                      aria-label="Add a work set for {name}">Add set</button>''' if assess else ""

        rows.append(f"""
          <tr role="row" id="{checkbox_id}-row-{row_number}" data-lift-log data-name="{name}"
              data-key="{escape(exercise['key'])}" data-date="{day:%Y-%m-%d}" data-week="{week_index + 1}">
            <th scope="row" role="rowheader">{name}<span class="exercise-role">{role}{logged}</span></th>
            <td role="cell"><span class="mobile-label" aria-hidden="true">Load</span><span class="load">{weight}</span></td>
            <td role="cell"><span class="mobile-label" aria-hidden="true">Sets × reps</span>{reps}</td>
            <td role="cell"><span class="mobile-label" aria-hidden="true">Rest</span>{_rest(week['rest_seconds'])}</td>
            <td role="cell" class="actual-cell">
              <div class="actual-set" data-work-set="1" role="group" aria-label="{name} actual set">
                {set_title}
                <label for="{load_id}">Actual lb
                  <input id="{load_id}" aria-label="{name} actual load in pounds"
                         data-save-text data-field="load" type="number" inputmode="decimal" min="0" step="any">
                </label>
                <label for="{reps_id}">Actual reps
                  <input id="{reps_id}" aria-label="{name} actual reps{' per side' if exercise.get('per_side') else ''}"
                         data-save-text data-field="reps" type="number" inputmode="numeric" min="1" max="999" step="1">
                </label>
              </div>
              {additional}
            </td>
          </tr>""")

    if not rows:
        return ""

    return f"""
    <article class="session lift">
      {_session_header(title, day, checkbox_id)}
      <table class="lift-table" role="table" aria-label="{escape(title)} exercises">
        <thead role="rowgroup">
          <tr role="row"><th scope="col" role="columnheader">Exercise</th>
              <th scope="col" role="columnheader">Load</th>
              <th scope="col" role="columnheader">Sets × reps</th>
              <th scope="col" role="columnheader">Rest</th>
              <th scope="col" role="columnheader">Actual work</th></tr>
        </thead>
        <tbody role="rowgroup">{''.join(rows)}</tbody>
      </table>
    </article>"""


def _run_session(description, day, week, checkbox_id):
    return f"""
    <article class="session run" data-run-log data-date="{day:%Y-%m-%d}" data-week="{week}">
      {_session_header('Easy cardio', day, checkbox_id)}
      <div class="session-body"><p>{escape(description)}</p></div>
      <fieldset class="run-log">
        <legend>Actual session</legend>
        <label>Miles
          <input id="{checkbox_id}-miles" data-save-text data-field="miles" type="number"
                 inputmode="decimal" min="0" max="100" step="any">
        </label>
        <label>Minutes incl. walks
          <input id="{checkbox_id}-minutes" data-save-text data-field="minutes" type="number"
                 inputmode="decimal" min="0.016666666666666666" max="600" step="any">
        </label>
        <label>Longest easy jog (min)
          <input id="{checkbox_id}-continuous" data-save-text data-field="continuous_minutes" type="number"
                 inputmode="decimal" min="0" max="600" step="any">
        </label>
        <label>Effort
          <select id="{checkbox_id}-effort" data-save-text data-field="effort">
            <option value="">Choose</option>
            <option value="easy">Easy</option>
            <option value="hard">Hard</option>
          </select>
        </label>
      </fieldset>
      <output class="run-pace"></output>
    </article>"""


def _progress(exercises, peak_index, assessment):
    rows = []
    for exercise in exercises:
        weeks = exercise["weeks"]
        estimate = exercise.get("one_rm")
        baseline = f"{estimate:.0f} lb" if estimate is not None else "—"
        if exercise.get("baseline_load") is not None and exercise.get("baseline_reps") is not None:
            baseline += (
                f'<span class="load-note">From {_load(exercise["baseline_load"])} × '
                f'{exercise["baseline_reps"]}</span>'
            )
        first = _load(weeks[0]["weight"])
        peak = _load(weeks[peak_index]["weight"])
        test = assessment.get(exercise["key"])
        test_label = "Choose load" if test is not None and test["weight"] is None else _load(
            test["weight"] if test is not None else None
        )
        rows.append(f"""
          <tr role="row">
            <th scope="row" role="rowheader">{escape(exercise['name'])}</th>
            <td role="cell"><span class="mobile-label" aria-hidden="true">Starting est. 1RM</span>{baseline}</td>
            <td role="cell"><span class="mobile-label" aria-hidden="true">Week 1</span>{first}</td>
            <td role="cell"><span class="mobile-label" aria-hidden="true">Week {peak_index + 1}</span>{peak}</td>
            <td role="cell"><span class="mobile-label" aria-hidden="true">Week {peak_index + 3} target</span>{test_label}</td>
          </tr>""")

    return f"""
    <details class="plan-panel" id="lift-overview">
      <summary>Lift progression</summary>
      <div class="table-scroll" tabindex="0" role="region" aria-label="Lift progression table">
        <table class="progress-table" role="table">
          <thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">Exercise</th>
              <th scope="col" role="columnheader">Starting est. 1RM</th>
              <th scope="col" role="columnheader">Week 1</th>
              <th scope="col" role="columnheader">Week {peak_index + 1}</th>
              <th scope="col" role="columnheader">Week {peak_index + 3} target</th></tr></thead>
          <tbody role="rowgroup">{''.join(rows)}</tbody>
        </table>
      </div>
    </details>"""


def _previous_log(prior_log, exercises):
    if not prior_log:
        return ""

    rows = []
    entries = []
    for key, value in prior_log.items():
        date, _, movement = key.partition(".")
        movement, _, set_number = movement.partition(".")
        entries.append((date, movement, int(set_number) if set_number.isdigit() else 1, value))

    for date, movement, set_number, value in sorted(entries):
        parts = value.split()
        if movement == "run" and len(parts) == 4:
            miles, minutes, continuous, effort = parts
            label = "Cardio"
            measures = [f"{minutes} min"]
            if miles != "-":
                measures.append(f"{miles} mi")
            if continuous != "-":
                measures.append(f"{continuous} min longest jog")
            measures.append(effort)
            result = " · ".join(measures)
        else:
            label = exercises.get(movement, {}).get("name") or movement.replace("_", " ").title()
            if set_number > 1:
                label += f" · Set {set_number}"
            result = f"{parts[0]} lb × {parts[1]}" if len(parts) == 2 else value
        rows.append(f"""
          <tr role="row">
            <td role="cell"><span class="mobile-label" aria-hidden="true">Date</span>{escape(date)}</td>
            <th scope="row" role="rowheader">{escape(label)}</th>
            <td role="cell"><span class="mobile-label" aria-hidden="true">Actual result</span>{escape(result)}</td>
          </tr>""")

    return f"""
    <details class="plan-panel" id="previous-log">
      <summary>Previous block log</summary>
      <div class="table-scroll" role="region" aria-label="Previous block results" tabindex="0">
        <table class="prior-log" role="table">
          <thead role="rowgroup"><tr role="row"><th scope="col" role="columnheader">Date</th>
              <th scope="col" role="columnheader">Exercise or run</th>
              <th scope="col" role="columnheader">Actual result</th></tr></thead>
          <tbody role="rowgroup">{''.join(rows)}</tbody>
        </table>
      </div>
    </details>"""


def _next_block_config(name, goal, level, cycle, next_start, lift_offsets, week_count,
                       exercises, exercise_changes, running_baseline, nutrition_settings):
    lifts = {}
    for key, exercise in exercises.items():
        load, reps = exercise.get("baseline_load"), exercise.get("baseline_reps")
        lifts[key] = {
            "actual": f"{load:.15g} {reps}" if load is not None and reps is not None else "",
            "increment": exercise.get("load_increment"),
        }

    running_baseline = running_baseline or {}
    config = {
        "plan": {
            "name": name,
            "focus": goal,
            "lifting_days": len(lift_offsets),
            "lifting_level": level,
            "start_date": f"{next_start:%Y-%m-%d}",
            "cycle": cycle + 1,
        },
        "adjustments": {key: value or "skip" for key, value in (exercise_changes or {}).items()},
        "lifts": lifts,
        "running": {key: running_baseline.get(key) for key in (
            "miles", "minutes", "continuous_minutes", "effort",
        )},
        "nutrition": nutrition_settings or {},
        "build_weeks": week_count - 2,
        "test_week": week_count,
    }
    return json.dumps(config, ensure_ascii=True).replace("<", "\\u003c")


def render_program(
    *, name, goal, level, start_date, lift_days, lift_offsets, lift_titles,
    run_weeks=(), run_offsets=(), run_level=None, nutrition_html="",
    cycle=1, exercise_changes=None, running_baseline=None, prior_log=None, next_plan_url=None,
    nutrition_settings=None,
):
    unique = {}
    for day in lift_days:
        for exercise in day:
            unique.setdefault(exercise["key"], exercise)
    week_count = len(next(iter(unique.values()))["weeks"]) if unique else max(len(run_weeks), 9)
    peak_index = week_count - 3
    end_date = start_date + timedelta(weeks=week_count, days=-1)
    next_start = end_date + timedelta(days=7 - end_date.weekday())
    config = _next_block_config(
        name, goal, level, cycle, next_start, lift_offsets, week_count,
        unique, exercise_changes, running_baseline, nutrition_settings,
    )
    assessment_weeks = {
        exercise["key"]: exercise["weeks"][-1] for day in lift_days for exercise in day
        if exercise["weeks"][-1]["sets"]
    }
    is_cardio = goal == "cardio"
    title = "Cardio & strength" if is_cardio else "Strength & muscle"
    hue = randbelow(360)
    accent = (hue + 125 + randbelow(111)) % 360

    storage_key = "training-plan-" + token_hex(12)
    lifts = dict(zip(lift_offsets, zip(lift_titles, lift_days)))
    week_navigation = []
    week_options = []
    weeks = []

    for i in range(week_count):
        number = i + 1
        start = start_date + timedelta(weeks=i)
        end = start + timedelta(days=6)
        assessment = i == week_count - 1
        taper = i == week_count - 2
        label = "Benchmark" if assessment else "Taper" if taper else "Build"
        short_nav = "Test" if assessment else f"W{number}"
        long_nav = f"W{number} Test" if assessment else f"W{number}"
        option_label = f"Week {number} · {label}" if taper or assessment else f"Week {number}"
        week_options.append(f'<option value="week-{number}">{option_label}</option>')
        week_navigation.append(f"""
          <li><a href="#week-{number}" aria-label="Week {number}, {label.lower()}">
            <span class="long">{long_nav}</span><span class="short">{short_nav}</span>
          </a></li>""")
        sessions = []
        runs = dict(zip(run_offsets, run_weeks[i])) if i < len(run_weeks) else {}
        for offset in sorted(lifts.keys() | runs.keys()):
            date = start + timedelta(days=offset)
            if offset in lifts:
                lift_title, exercises = lifts[offset]
                sessions.append(_workout(exercises, i, lift_title, date, f"lift-{number}-{offset}"))
            if offset in runs:
                sessions.append(_run_session(runs[offset], date, number, f"cardio-{number}-{offset}"))

        note = ""
        if taper:
            note = '<p class="week-note">Use the lighter prescriptions to arrive fresh for the benchmark.</p>'
        if assessment:
            note = ('<p class="week-note">Warm up in stages. Use the suggested benchmark load if you '
                    'completed the build work and warm-ups feel normal. Your last clean build load is a '
                    'starting point if you need to go lighter. Use the same setup as before. '
                    'Log the actual weight and clean reps for every work set you do. The first complete set of 1–20 reps '
                    'for each exercise carries forward for the next plan. Keep technique checks easy '
                    'and pain-free. Stop if technique slips.</p>'
                    '<output id="assessment-progress" class="assessment-progress" aria-live="polite" hidden></output>')
        previous = f'<a href="#week-{number - 1}">← Week {number - 1}</a>' if i else ""
        next_label = "Benchmark →" if i + 1 == week_count - 1 else f"Week {number + 1} →"
        following = f'<a href="#week-{number + 1}" class="next-week">{next_label}</a>' if not assessment else ""
        weeks.append(f"""
  <section class="week{' assessment' if assessment else ''}" id="week-{number}" aria-labelledby="title-{number}">
    <div class="week-heading">
      <div>
        <p class="eyebrow">{label}</p>
        <h2 id="title-{number}" tabindex="-1">Week {number}</h2>
        <p>{_date_range(start, end)}</p>
      </div>
      <p class="week-count" aria-live="polite"></p>
    </div>
    {note}
    {''.join(sessions)}
    <div class="week-links">{previous}{following}</div>
  </section>""")

    run_guidance = ""
    if is_cardio:
        run_guidance = (f'<p><strong>Cardio.</strong> {escape(CARDIO_SESSION_GUIDE)} '
                        f'{escape(CARDIO_RECOVERY_GUIDE)}</p>')

    run_fact = f'<div><dt>Running level</dt><dd>{escape(run_level.title())}</dd></div>' if run_level else ""
    runs_per_week = len(run_offsets)
    run_count = f'<div><dt>Cardio per week</dt><dd>{runs_per_week} sessions</dd></div>' if is_cardio else ""
    lift_count = sum(bool(day) for day in lift_days)
    lift_count_label = "1 session" if lift_count == 1 else f"{lift_count} sessions"
    nutrition_link = '<a href="#nutrition">Nutrition</a>' if nutrition_html else ""

    return f"""<!doctype html>
<html lang="en" style="--hue: {hue}; --accent-hue: {accent};">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
  <title>{escape(name)} · {title}</title>
  <style>{STYLES}</style>
</head>
<body>
  <a class="skip-link" href="#schedule">Skip to workouts</a>
  <header class="topbar" id="top">
    <div class="container">
      <a class="wordmark" href="#top">Training plan</a>
      <nav class="utility" aria-label="Plan tools">
        <a href="#training-guide">How to train</a>
        <a href="#lift-overview">Lift progression</a>
        <a href="#training-notes">Notes</a>
        {nutrition_link}
        <a href="#next-block">Next block</a>
      </nav>
    </div>
  </header>
  <main class="container" data-start="{start_date:%Y-%m-%d}" data-storage-key="{storage_key}">
    <section class="hero" aria-labelledby="plan-title">
      <div>
        <p class="eyebrow">{escape(name)}’s plan · Block {cycle}</p>
        <h1 id="plan-title">{title}</h1>
        <p class="hero-date">{_date_range(start_date, end_date)}</p>
      </div>
      <dl class="meta">
        <div><dt>Lifting level</dt><dd>{escape(level.title())}</dd></div>
        <div><dt>Lifting per week</dt><dd>{lift_count_label}</dd></div>
        {run_fact}{run_count}
      </dl>
    </section>
    <nav class="week-nav" aria-label="Jump to a training week">
      <label class="week-picker" for="week-picker">
        Workout week
        <select id="week-picker">{''.join(week_options)}</select>
      </label>
      <ol>{''.join(week_navigation)}</ol>
    </nav>
    <details class="plan-panel" id="training-guide">
      <summary>How to train</summary>
      <div class="guide-body">
        <dl class="guide-list">
          <div><dt>Main lift</dt><dd>3–6 reps for strength</dd></div>
          <div><dt>Main accessory</dt><dd>7–10 reps for muscle</dd></div>
          <div><dt>Accessory</dt><dd>11–15 reps for muscle</dd></div>
        </dl>
        <p><strong>Work sets.</strong> Warm up with lighter sets. Use the listed weight for every work set.
           Keep reps controlled and stop when technique slips or the next rep would be a grind.
           Log one representative clean set in weeks 1–8 and every work set you perform in week 9.</p>
        <p><strong>Progression.</strong> Move up when you finish every set with controlled reps.
           If you miss reps, repeat the previous load before increasing it. If equipment makes the next jump too big,
           use smaller increments if available or add clean reps within the range at the same weight.
           Where you see “Choose load,” start with a weight that makes every rep comfortably repeatable.</p>
        <p><strong>Modifications.</strong> Train with the reduced suggestion only if the movement is pain-free.
           Skip any exercise that hurts and consult a qualified healthcare professional about pain or injury.</p>
        {run_guidance}
      </div>
    </details>
    <div id="schedule" aria-label="Workout schedule">{''.join(weeks)}</div>
    <div class="extras">
      {_progress(unique.values(), peak_index, assessment_weeks)}
      {_previous_log(prior_log, unique)}
      <section id="training-notes" class="plan-panel" aria-labelledby="notes-title">
        <h2 id="notes-title">Training notes</h2>
        <p>Session checkmarks, workout logs and notes save in this browser when storage is available.</p>
        <label for="plan-notes">Load changes, running progress or recovery</label>
        <textarea id="plan-notes" data-save-text rows="4"></textarea>
        <output class="save-status" aria-live="polite"></output>
      </section>
      {nutrition_html}
      <section id="next-block" class="plan-panel" data-next-plan-url="{escape(next_plan_url or '')}"
               aria-labelledby="next-block-title">
        <h2 id="next-block-title">Next training block</h2>
        <p>Review your starting loads and running markers before creating block {cycle + 1}.
           The next block defaults to {next_start:%A}, {next_start:%b} {next_start.day}.</p>
        <div class="actions" id="next-block-actions" hidden>
          <button id="review-next-block" type="button">Review next block</button>
          <button id="copy-next-block" type="button">Copy next block</button>
          <button id="create-next-block" type="button" hidden>Create next plan</button>
        </div>
        <div id="next-block-review" hidden>
          <label for="next-block-text">Editable settings and current workout log</label>
          <textarea id="next-block-text" data-save-text rows="12" spellcheck="false" autocapitalize="none"></textarea>
          <button id="rebuild-next-block" type="button" hidden>Replace draft edits with current logs</button>
          <p>For terminal import, run <code>python3 health/code/main.py</code> from the repository root,
             paste the entire block and press Enter after <code>END TRAINING PLAN</code>.</p>
        </div>
        <output id="next-block-status" class="save-status" aria-live="polite"></output>
        <noscript><p>Enable JavaScript to save entries or prepare the next block.</p></noscript>
      </section>
    </div>
  </main>
  <template id="additional-work-set-template">
    <div class="actual-set" role="group" data-work-set>
      <span class="actual-set-title" data-work-set-title></span>
      <label>Actual lb
        <input data-field="load" type="number" inputmode="decimal" min="0" step="any">
      </label>
      <label>Actual reps
        <input data-field="reps" type="number" inputmode="numeric" min="1" max="999" step="1">
      </label>
      <button class="remove-benchmark-set" type="button" data-remove-work-set>Remove set</button>
    </div>
  </template>
  <script id="next-block-config" type="application/json">{config}</script>
  <script>{SCRIPT}</script>
</body>
</html>
"""
