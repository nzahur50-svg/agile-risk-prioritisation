/* Read a Jira CSV export and derive the model's factors from it.
 *
 * Everything happens in the browser: the file is never uploaded anywhere.
 *
 * Each rule below states the Jira evidence it uses and the threshold it applies.
 * The thresholds are stated assumptions, not measurements: the 1,381 training
 * projects never defined, for example, what sprint-churn rate counts as
 * "Volatile". Calibrating them against practitioner judgement is Stage 2 work.
 */
(function (global) {
'use strict';

const DAY = 864e5, MONTH = 30.44;
const ACTIVE_DAYS = 45;          // "still on the team" = some activity in this window
const DEFAULT_SPRINT_DAYS = 14;
const DEBT = /(^|[\s,;-])(tech[-_ ]?debt|debt|refactor|legacy|cleanup)([\s,;-]|$)/i;
const DONE = /^(done|closed|resolved|complete[d]?|shipped)$/i;

/* ---------------------------------------------------------------- CSV ---- */
function parseCSV(text) {
  text = text.replace(/^﻿/, '');
  const rows = [];
  let row = [], field = '', q = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (q) {
      if (c === '"') { if (text[i + 1] === '"') { field += '"'; i++; } else q = false; }
      else field += c;
    } else if (c === '"') q = true;
    else if (c === ',') { row.push(field); field = ''; }
    else if (c === '\r') { /* skip */ }
    else if (c === '\n') { row.push(field); rows.push(row); row = []; field = ''; }
    else field += c;
  }
  if (field !== '' || row.length) { row.push(field); rows.push(row); }
  if (!rows.length) throw new Error('The file is empty.');
  const header = rows.shift().map(h => h.trim());
  // Jira repeats column names (Sprint, Labels, Comment...). Keep every copy.
  return rows.filter(r => r.some(c => c.trim() !== '')).map(r => {
    const o = {};
    header.forEach((h, i) => {
      const v = (r[i] || '').trim();
      if (!v) return;
      (o[h] = o[h] || []).push(v);
    });
    return o;
  });
}
const one = (iss, name) => (iss[name] && iss[name][0]) || '';
const all = (iss, name) => iss[name] || [];

/* --------------------------------------------------------------- dates --- */
const MON = {jan:0,feb:1,mar:2,apr:3,may:4,jun:5,jul:6,aug:7,sep:8,oct:9,nov:10,dec:11};
function parseDate(s) {
  if (!s) return null;
  let m = s.match(/^(\d{1,2})[\/ -]([A-Za-z]{3})[A-Za-z]*[\/ -](\d{2,4})/);   // 20/Jul/26
  if (m) {
    let y = +m[3]; if (y < 100) y += 2000;
    const mo = MON[m[2].toLowerCase()];
    if (mo !== undefined) return new Date(y, mo, +m[1]);
  }
  m = s.match(/^(\d{4})-(\d{2})-(\d{2})/);                                     // 2026-07-20
  if (m) return new Date(+m[1], +m[2] - 1, +m[3]);
  m = s.match(/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})/);                             // 20/07/2026
  if (m) { let y = +m[3]; if (y < 100) y += 2000; return new Date(y, +m[2] - 1, +m[1]); }
  const d = new Date(s);
  return isNaN(d) ? null : d;
}

/* --------------------------------------------------------------- field --- */
const FIELD = {
  key:      ['Issue key', 'Key', 'Issue id'],
  summary:  ['Summary', 'Title'],
  type:     ['Issue Type', 'Issue type', 'Type'],
  status:   ['Status'],
  category: ['Status Category', 'Status category'],
  priority: ['Priority'],
  assignee: ['Assignee'],
  created:  ['Created'],
  updated:  ['Updated'],
  resolved: ['Resolved', 'Resolution date', 'Resolutiondate'],
  due:      ['Due Date', 'Due date', 'Duedate'],
  project:  ['Project key', 'Project Key'],
  comp:     ['Component/s', 'Components', 'Component'],
  points:   ['Custom field (Story Points)', 'Custom field (Story point estimate)',
             'Story Points', 'Story point estimate', 'Points'],
  labels:   ['Labels', 'Label'],
  sprint:   ['Sprint'],
  blocked:  ['Inward issue link (is blocked by)', 'Inward issue link (Blocks)',
             'Inward issue link (Dependency)', 'Outward issue link (is blocked by)'],
  comment:  ['Comment', 'Comments'],
};
function pick(iss, kind) { for (const n of FIELD[kind]) if (iss[n]) return one(iss, n); return ''; }
function pickAll(iss, kind) { let out = []; for (const n of FIELD[kind]) if (iss[n]) out = out.concat(iss[n]); return out; }

/* ------------------------------------------------------------ normalise -- */
function normalise(raw) {
  return raw.map(r => {
    const pts = parseFloat(pick(r, 'points'));
    const status = pick(r, 'status'), cat = pick(r, 'category');
    return {
      key: pick(r, 'key'),
      summary: pick(r, 'summary') || pick(r, 'key'),
      type: pick(r, 'type'),
      status, done: DONE.test(cat) || DONE.test(status),
      blockedFlag: /block/i.test(status),
      priority: pick(r, 'priority'),
      assignee: pick(r, 'assignee'),
      created: parseDate(pick(r, 'created')),
      updated: parseDate(pick(r, 'updated')),
      resolved: parseDate(pick(r, 'resolved')),
      due: parseDate(pick(r, 'due')),
      project: pick(r, 'project') || (pick(r, 'key').split('-')[0] || ''),
      components: pickAll(r, 'comp').filter(Boolean),
      points: isNaN(pts) ? 0 : pts,
      labels: pickAll(r, 'labels'),
      sprints: pickAll(r, 'sprint').filter(Boolean),
      blockedBy: pickAll(r, 'blocked').filter(Boolean),
      comments: pickAll(r, 'comment').length,
    };
  }).filter(i => i.key);
}

/* ------------------------------------------------------------- sprints --- */
function sprintOrder(issues) {
  const names = new Set();
  issues.forEach(i => i.sprints.forEach(s => names.add(s)));
  const num = s => { const m = s.match(/(\d+)\s*$/); return m ? +m[1] : NaN; };
  const list = [...names];
  // Order by the trailing number if every sprint has one, otherwise by first activity.
  if (list.length && list.every(s => !isNaN(num(s)))) return list.sort((a, b) => num(a) - num(b));
  const first = s => Math.min(...issues.filter(i => i.sprints.includes(s))
    .map(i => +(i.resolved || i.updated || i.created) || Infinity));
  return list.sort((a, b) => first(a) - first(b));
}
// A sprint's start is taken as the earliest activity on its issues.
function sprintStart(issues, name) {
  const ts = issues.filter(i => i.sprints.includes(name))
    .map(i => +(i.resolved || i.updated || i.created)).filter(Boolean);
  return ts.length ? new Date(Math.min(...ts)) : null;
}
function sprintDays(issues, order) {
  const starts = order.map(s => sprintStart(issues, s)).filter(Boolean);
  if (starts.length < 2) return DEFAULT_SPRINT_DAYS;
  const gaps = [];
  for (let i = 1; i < starts.length; i++) gaps.push((starts[i] - starts[i - 1]) / DAY);
  gaps.sort((a, b) => a - b);
  const med = gaps[Math.floor(gaps.length / 2)];
  return med >= 5 && med <= 42 ? Math.round(med) : DEFAULT_SPRINT_DAYS;
}

/* --------------------------------------------------- helpers for values -- */
const clamp = (x, lo, hi) => Math.min(hi, Math.max(lo, x));
// Place a 0..1 indicator on the training data's own distribution for that factor.
function atPercentile(meta, q) {
  const pts = [[0, meta.min], [0.25, meta.p25], [0.5, meta.median], [0.75, meta.p75], [1, meta.max]];
  q = clamp(q, 0, 1);
  for (let i = 1; i < pts.length; i++) {
    if (q <= pts[i][0]) {
      const [q0, v0] = pts[i - 1], [q1, v1] = pts[i];
      return v0 + (v1 - v0) * (q1 === q0 ? 0 : (q - q0) / (q1 - q0));
    }
  }
  return meta.max;
}
const round = (v, dec) => Number(v.toFixed(dec || 0));
const pctTxt = x => (100 * x).toFixed(0) + '%';

/* ------------------------------------------------------------- derive ---- */
function derive(csvText, model) {
  const issues = normalise(parseCSV(csvText));
  if (issues.length < 5) throw new Error('Only ' + issues.length + ' issues were read. Export at least a few sprints of issues.');

  const order = sprintOrder(issues);
  const current = order[order.length - 1] || null;
  const sprinted = issues.filter(i => i.sprints.length);
  const sLen = sprintDays(issues, order);
  const created = issues.map(i => i.created).filter(Boolean);
  const start = created.length ? new Date(Math.min(...created)) : null;
  const ends = issues.map(i => i.due).filter(Boolean)
    .concat(issues.map(i => i.resolved).filter(Boolean));
  const today = new Date();
  const out = [];
  const num = c => model.num_meta[c];

  // `raw` is the value measured from Jira before clamping, so the table can say
  // honestly when a project is outside anything the model was trained on.
  const churnLate = new Set();
  const MAX_EV = 40;   // keep the evidence list readable
  // Keep the full count even though only the first MAX_EV issues are listed.
  const withTotal = (list, note) => { const r = refs(list, note); r._total = list.length; return r; };
  const refs = (list, note) => list.slice(0, MAX_EV).map(i => ({
    key: i.key, summary: i.summary, done: i.done,
    note: typeof note === 'function' ? note(i) : note,
  }));
  const add = (factor, value, rule, evidence, confidence, raw, issues) => {
    if (value === null || value === undefined || (typeof value === 'number' && !isFinite(value))) return;
    let capped = null;
    const mm = raw !== undefined && typeof value === 'number' ? num(factor) : null;
    if (mm && (raw < mm.min - 1e-9 || raw > mm.max + 1e-9)) {
      const m = mm;
      capped = 'measured ' + round(raw, m.decimals) + ', beyond the ' +
               round(m.min, m.decimals) + '–' + round(m.max, m.decimals) +
               ' range of the training projects, so it is capped';
    }
    out.push({ factor, value, rule, evidence, confidence: confidence || 'good', capped,
               issues: issues && issues.length ? issues : null,
               issueTotal: issues ? issues._total || issues.length : 0 });
  };

  /* 1. Methodology ------------------------------------------------------- */
  add('Methodology_Used', order.length ? 'Scrum' : 'Kanban',
      'Scrum if the export contains sprints, otherwise Kanban.',
      order.length ? order.length + ' sprints found' : 'no Sprint column with values');

  /* 2. Team size --------------------------------------------------------- */
  const recent = issues.filter(i => i.updated && (today - i.updated) / DAY <= ACTIVE_DAYS);
  const activeNames = new Set(recent.map(i => i.assignee).filter(Boolean));
  const allNames = new Set(issues.map(i => i.assignee).filter(Boolean));
  if (activeNames.size) {
    const m = num('Team_Size');
    add('Team_Size', round(clamp(activeNames.size, m.min, m.max), 0),
        'Distinct assignees with activity in the last ' + ACTIVE_DAYS + ' days.',
        activeNames.size + ' of ' + allNames.size + ' people active', 'good', activeNames.size);
  }

  /* 3. Turnover ---------------------------------------------------------- */
  if (allNames.size >= 3) {
    const gone = [...allNames].filter(n => !activeNames.has(n) &&
      issues.filter(i => i.assignee === n).length >= 2);
    const m = num('Team_Turnover_Rate');
    add('Team_Turnover_Rate', round(clamp(gone.length / allNames.size, m.min, m.max), 2),
        'People who worked on 2+ issues but have had no activity for ' + ACTIVE_DAYS + ' days, as a share of everyone seen.',
        gone.length ? gone.length + ' of ' + allNames.size + ' left: ' + gone.join(', ') : 'nobody has gone quiet',
        gone.length ? 'estimate' : 'good', gone.length / allNames.size,
        withTotal(issues.filter(i => gone.includes(i.assignee)).sort((x, y) => x.done - y.done), i =>
          'was ' + i.assignee + (i.done ? ', finished' : ', still open')));
  }

  /* 4. Timeline and start ------------------------------------------------ */
  if (start) {
    add('Project_Start_Month', start.getMonth() + 1,
        'Calendar month of the earliest issue created.',
        start.toDateString());
    if (ends.length) {
      const end = new Date(Math.max(...ends));
      const m = num('Estimated_Timeline_Months');
      add('Estimated_Timeline_Months', round(clamp((end - start) / DAY / MONTH, m.min, m.max), 0),
          'Earliest issue created to the latest due date, in months.',
          start.toDateString() + ' → ' + end.toDateString(), 'good', (end - start) / DAY / MONTH);
    }
  }

  /* 5. How long the project has been in its current phase ---------------- */
  const doneIssues = issues.filter(i => i.done && i.resolved).sort((a, b) => a.resolved - b.resolved);
  if (doneIssues.length >= 4) {
    const half = doneIssues[Math.floor(doneIssues.length / 2)].resolved;
    const m = num('Current_Phase_Duration_Months');
    add('Current_Phase_Duration_Months', round(clamp((today - half) / DAY / MONTH, m.min, m.max), 0),
        'Months since the project passed the halfway point of its completed work.',
        'halfway on ' + half.toDateString(), 'estimate', (today - half) / DAY / MONTH);
  }

  /* 6. Project phase ----------------------------------------------------- */
  const doneShare = issues.filter(i => i.done).length / issues.length;
  add('Project_Phase',
      doneShare < 0.10 ? 'Initiation' : doneShare < 0.25 ? 'Planning' :
      doneShare < 0.85 ? 'Execution' : doneShare < 0.98 ? 'Monitoring' : 'Closure',
      'Share of issues done: under 10% Initiation, under 25% Planning, under 85% Execution, under 98% Monitoring, else Closure.',
      pctTxt(doneShare) + ' of ' + issues.length + ' issues done');

  /* 7. Schedule pressure, from the current sprint's burndown ------------- */
  let burndown = null;
  if (current) {
    const cur = issues.filter(i => i.sprints.includes(current));
    const committed = cur.reduce((s, i) => s + i.points, 0);
    const cStart = sprintStart(issues, current);
    if (committed > 0 && cStart) {
      const elapsed = clamp((today - cStart) / DAY / sLen, 0.1, 1);
      const remaining = cur.filter(i => !i.done).reduce((s, i) => s + i.points, 0);
      const ideal = committed * (1 - elapsed);
      // Being a third of the sprint's points behind the ideal line is treated as
      // the worst case seen in the training data.
      const behind = clamp((remaining - ideal) / committed, 0, 1);
      const m = num('Schedule_Pressure');
      add('Schedule_Pressure', round(atPercentile(m, behind / 0.3), 2),
          'Current sprint: how far the burndown sits above the ideal line, placed on the training data\'s own scale.',
          remaining + ' of ' + committed + ' points left with ' + pctTxt(elapsed) + ' of the sprint gone (ideal: ' + ideal.toFixed(0) + ')',
          'estimate', undefined,
          withTotal(cur.filter(i => !i.done).sort((a, b) => b.points - a.points),
                    i => i.points + (i.points === 1 ? ' point, ' : ' points, ') + (i.status || 'open')));
      // points for the chart
      const pts = [];
      for (let d = 0; d <= sLen; d++) {
        const at = new Date(+cStart + d * DAY);
        if (at > today) break;
        const left = cur.filter(i => !(i.done && i.resolved && i.resolved <= at)).reduce((s, i) => s + i.points, 0);
        pts.push({ day: d, left });
      }
      burndown = { sprint: current, days: sLen, committed, points: pts, start: cStart };
    }
  }

  /* 8. Scope added after planning --------------------------------------- */
  if (start) {
    const monthsIn = (today - start) / DAY / MONTH;
    if (monthsIn > 1.5) {
      const after = issues.filter(i => i.created && (i.created - start) / DAY > 30).length;
      const m = num('Change_Request_Frequency');
      add('Change_Request_Frequency', round(clamp(after / (monthsIn - 1), m.min, m.max), 2),
          'Issues created after the project\'s first month, per month since.',
          after + ' issues over ' + (monthsIn - 1).toFixed(1) + ' months', 'good', after / (monthsIn - 1),
          withTotal(issues.filter(i => i.created && (i.created - start) / DAY > 30)
                          .sort((a, b) => b.created - a.created),
                    i => 'raised ' + i.created.toDateString().slice(4)));
    }
  }

  /* 9. Requirement stability, from sprint churn -------------------------- */
  if (sprinted.length >= 5) {
    const spill = sprinted.filter(i => i.sprints.length > 1).length / sprinted.length;
    let lateAdds = 0, counted = 0;
    order.forEach(s => {
      const st = sprintStart(issues, s); if (!st) return;
      issues.filter(i => i.sprints.includes(s)).forEach(i => {
        counted++; if (i.created && i.created > st) { lateAdds++; churnLate.add(i.key); }
      });
    });
    const late = counted ? lateAdds / counted : 0;
    const churn = (spill + late) / 2;
    add('Requirement_Stability', churn < 0.15 ? 'Stable' : churn < 0.30 ? 'Moderate' : 'Volatile',
        'Sprint churn = average of (issues carried into another sprint) and (issues created after their sprint started). Under 15% Stable, under 30% Moderate, else Volatile.',
        'churn ' + pctTxt(churn) + ' (' + pctTxt(spill) + ' carried over, ' + pctTxt(late) + ' added mid-sprint)',
        'estimate', undefined,
        withTotal(sprinted.filter(i => i.sprints.length > 1 || churnLate.has(i.key)).sort((x, y) => x.done - y.done), i =>
          i.sprints.length > 1 ? 'carried through ' + i.sprints.length + ' sprints' : 'added after its sprint started'));
  }

  /* 10. External dependencies ------------------------------------------- */
  const myKeys = {};
  issues.forEach(i => { if (i.project) myKeys[i.project] = 1; });
  const blockers = new Set();
  issues.forEach(i => i.blockedBy.forEach(b => {
    const k = (b.match(/([A-Z][A-Z0-9_]+)-\d+/) || [])[1];
    if (k && !myKeys[k]) blockers.add(b.match(/[A-Z][A-Z0-9_]+-\d+/)[0]);
  }));
  const anyBlock = issues.some(i => i.blockedBy.length);
  if (anyBlock || issues.some(i => i.blockedFlag)) {
    const m = num('External_Dependencies_Count');
    add('External_Dependencies_Count', round(clamp(blockers.size, m.min, m.max), 0),
        'Distinct blocking issues that belong to another Jira project.',
        blockers.size ? [...blockers].join(', ') : 'none outside ' + Object.keys(myKeys).join('/'), 'good', blockers.size,
        withTotal(issues.filter(i => i.blockedBy.length || i.blockedFlag), i =>
          i.blockedBy.length ? 'blocked by ' + i.blockedBy.join(', ') : 'status is ' + i.status));
  }

  /* 11. Cross-functional dependencies ------------------------------------ */
  const linked = issues.filter(i => i.blockedBy.length || i.blockedFlag);
  if (linked.length) {
    const comps = new Set(); linked.forEach(i => i.components.forEach(c => comps.add(c)));
    const m = num('Cross_Functional_Dependencies');
    add('Cross_Functional_Dependencies', round(clamp(comps.size, m.min, m.max), 0),
        'Distinct components involved in blocked or blocking issues.',
        comps.size ? [...comps].join(', ') : 'no components set', 'estimate', comps.size,
        withTotal(linked, i => i.components.join(', ') || 'no component set'));
  }

  /* 12. Technical debt --------------------------------------------------- */
  const debt = issues.filter(i => i.labels.some(l => DEBT.test(l))).length;
  if (issues.some(i => i.labels.length)) {
    const m = num('Technical_Debt_Level');
    add('Technical_Debt_Level', round(clamp(debt / issues.length, m.min, m.max), 2),
        'Share of issues labelled tech-debt, debt, refactor, legacy or cleanup.',
        debt + ' of ' + issues.length + ' issues', 'good', debt / issues.length,
        withTotal(issues.filter(i => i.labels.some(l => DEBT.test(l)))
                        .sort((a, b) => a.done - b.done),
                  i => i.labels.join(', ') + (i.done ? '' : ', still open')));
  }

  /* 13. Past delivery ---------------------------------------------------- */
  const closedSprints = order.slice(0, -1);
  if (closedSprints.length) {
    let cm = 0, dn = 0;
    closedSprints.forEach(s => issues.filter(i => i.sprints.includes(s)).forEach(i => {
      cm += i.points; if (i.done) dn += i.points;
    }));
    if (cm > 0) {
      const m = num('Previous_Delivery_Success_Rate');
      add('Previous_Delivery_Success_Rate', round(clamp(dn / cm, m.min, m.max), 2),
          'Story points finished divided by points committed, over all completed sprints.',
          dn + ' of ' + cm + ' points across ' + closedSprints.length + ' sprints', 'good', dn / cm,
          withTotal(issues.filter(i => !i.done && i.sprints.some(sp => closedSprints.includes(sp))),
                    i => i.points + (i.points === 1 ? ' point' : ' points') + ' committed in ' + i.sprints.join(', ') + ' and not finished'));
    }
  }

  /* 14. Incident history -------------------------------------------------- */
  const bugs = issues.filter(i => /bug|incident|defect/i.test(i.type));
  if (bugs.length) {
    const bad = bugs.filter(i => /highest|high|critical|blocker/i.test(i.priority)).length;
    const m = num('Historical_Risk_Incidents');
    add('Historical_Risk_Incidents', round(clamp(bad, m.min, m.max), 0),
        'Bug or incident issues raised at High priority or above.',
        bad + ' of ' + bugs.length + ' bugs were high priority', 'good', bad,
        withTotal(bugs.filter(i => /highest|high|critical|blocker/i.test(i.priority)).sort((x, y) => x.done - y.done),
                  i => i.priority + ' priority, ' + (i.done ? 'fixed' : 'still open')));
  }

  /* 15. Communication ----------------------------------------------------- */
  const comments = issues.reduce((s, i) => s + i.comments, 0);
  if (comments > 0) {
    const m = num('Communication_Frequency');
    add('Communication_Frequency', round(clamp(comments / issues.length, m.min, m.max), 2),
        'Comments per issue.',
        comments + ' comments on ' + issues.length + ' issues', 'estimate', comments / issues.length,
        withTotal(issues.filter(i => i.comments).sort((a, b) => b.comments - a.comments),
                  i => i.comments + (i.comments === 1 ? ' comment' : ' comments')));
  }

  /* 16. Priority ---------------------------------------------------------- */
  const pr = {};
  issues.forEach(i => { if (i.priority) pr[i.priority] = (pr[i.priority] || 0) + 1; });
  const top = Object.keys(pr).sort((a, b) => pr[b] - pr[a])[0];
  if (top) {
    const mapped = /highest|blocker|critical/i.test(top) ? 'Critical' :
                   /high|major/i.test(top) ? 'High' : /low|minor|trivial/i.test(top) ? 'Low' : 'Medium';
    add('Priority_Level', mapped,
        'The most common Jira priority on the issues.',
        top + ' on ' + pr[top] + ' of ' + issues.length + ' issues');
  }

  return {
    factors: out,
    burndown,
    summary: {
      issues: issues.length, sprints: order.length, current,
      sprintDays: sLen, people: allNames.size,
      points: issues.reduce((s, i) => s + i.points, 0),
      done: issues.filter(i => i.done).length,
      overdue: issues.filter(i => !i.done && i.due && i.due < today).length,
      projects: Object.keys(myKeys),
      range: start ? start.toDateString() : '',
    },
  };
}

global.JiraImport = { parseCSV, derive, ACTIVE_DAYS };
})(window);
