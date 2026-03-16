// Medical Note Classifier — Frontend Logic

const noteInput    = document.getElementById('noteInput');
const analyzeBtn   = document.getElementById('analyzeBtn');
const clearBtn     = document.getElementById('clearBtn');
const charCount    = document.getElementById('charCount');
const emptyState   = document.getElementById('emptyState');
const loadingState = document.getElementById('loadingState');
const results      = document.getElementById('results');

// ── Char counter ─────────────────────────────────────────────────────────────
noteInput.addEventListener('input', () => {
  const n = noteInput.value.length;
  charCount.textContent = `${n} character${n !== 1 ? 's' : ''}`;
});

// ── Clear ─────────────────────────────────────────────────────────────────────
clearBtn.addEventListener('click', () => {
  noteInput.value = '';
  charCount.textContent = '0 characters';
  showEmpty();
});

// ── Sample notes ─────────────────────────────────────────────────────────────
document.querySelectorAll('.sample-btn').forEach(btn => {
  btn.addEventListener('click', async () => {
    const key = btn.dataset.key;
    const res = await fetch(`/sample/${key}`);
    const data = await res.json();
    if (data.text) {
      noteInput.value = data.text;
      charCount.textContent = `${data.text.length} characters`;
    }
  });
});

// ── Tabs ──────────────────────────────────────────────────────────────────────
document.querySelectorAll('.tab').forEach(tab => {
  tab.addEventListener('click', () => {
    document.querySelectorAll('.tab').forEach(t => t.classList.remove('active'));
    document.querySelectorAll('.tab-content').forEach(c => c.classList.add('hidden'));
    tab.classList.add('active');
    document.getElementById(`tab-${tab.dataset.tab}`).classList.remove('hidden');
  });
});

// ── Analyze ───────────────────────────────────────────────────────────────────
analyzeBtn.addEventListener('click', async () => {
  const text = noteInput.value.trim();
  if (!text) {
    noteInput.focus();
    noteInput.style.borderColor = '#ef4444';
    setTimeout(() => noteInput.style.borderColor = '', 1200);
    return;
  }
  showLoading();
  try {
    const res  = await fetch('/analyze', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text }),
    });
    const data = await res.json();
    if (data.error) { alert(data.error); showEmpty(); return; }
    renderResults(data);
  } catch (e) {
    alert('Server error. Make sure Flask is running.');
    showEmpty();
  }
});

// ── State helpers ─────────────────────────────────────────────────────────────
function showEmpty()   { emptyState.classList.remove('hidden'); loadingState.classList.add('hidden'); results.classList.add('hidden'); }
function showLoading() { emptyState.classList.add('hidden');    loadingState.classList.remove('hidden'); results.classList.add('hidden'); }
function showResults() { emptyState.classList.add('hidden');    loadingState.classList.add('hidden'); results.classList.remove('hidden'); }

// ── Render ────────────────────────────────────────────────────────────────────
function renderResults(data) {
  renderStats(data.stats);
  renderHighlighted(data.highlighted_text);
  renderEntities(data.entities);
  renderPhenotypes(data.phenotypes);
  // reset to first tab
  document.querySelectorAll('.tab').forEach((t, i) => t.classList.toggle('active', i === 0));
  document.querySelectorAll('.tab-content').forEach((c, i) => c.classList.toggle('hidden', i !== 0));
  showResults();
}

function renderStats(stats) {
  const defs = [
    { label: 'Entities',    value: stats.total_entities,      color: '#60a5fa' },
    { label: 'Symptoms',    value: stats.symptoms_found,       color: '#fca5a5' },
    { label: 'Conditions',  value: stats.conditions_found,     color: '#93c5fd' },
    { label: 'Medications', value: stats.medications_found,    color: '#6ee7b7' },
    { label: 'Procedures',  value: stats.procedures_found,     color: '#fcd34d' },
    { label: 'Phenotypes',  value: stats.phenotypes_detected,  color: '#c4b5fd' },
  ];
  document.getElementById('statsRow').innerHTML = defs.map(d => `
    <div class="stat-card">
      <div class="stat-value" style="color:${d.color}">${d.value}</div>
      <div class="stat-label">${d.label}</div>
    </div>`).join('');
}

function renderHighlighted(html) {
  document.getElementById('highlightedText').innerHTML = html;
}

function renderEntities(entities) {
  const defs = [
    { key: 'symptoms',   label: 'Symptoms',   dot: '#ef4444', tagBg: 'rgba(239,68,68,0.15)',   tagColor: '#fca5a5' },
    { key: 'conditions', label: 'Conditions', dot: '#3b82f6', tagBg: 'rgba(59,130,246,0.15)',  tagColor: '#93c5fd' },
    { key: 'medications',label: 'Medications',dot: '#10b981', tagBg: 'rgba(16,185,129,0.15)',  tagColor: '#6ee7b7' },
    { key: 'procedures', label: 'Procedures', dot: '#f59e0b', tagBg: 'rgba(245,158,11,0.15)',  tagColor: '#fcd34d' },
  ];
  document.getElementById('entityGrid').innerHTML = defs.map(d => {
    const items = entities[d.key] || [];
    const tags  = items.length
      ? items.map(e => `<span class="entity-tag" style="background:${d.tagBg};color:${d.tagColor};border:1px solid ${d.tagColor}33">${e}</span>`).join('')
      : `<span class="entity-empty">None detected</span>`;
    return `
      <div class="entity-card">
        <div class="entity-card-header">
          <span class="entity-dot" style="background:${d.dot}"></span>
          <span class="entity-card-title">${d.label}</span>
          <span class="entity-count">${items.length}</span>
        </div>
        <div class="entity-tags">${tags}</div>
      </div>`;
  }).join('');
}

function renderPhenotypes(phenotypes) {
  const el = document.getElementById('phenotypeList');
  if (!phenotypes.length) {
    el.innerHTML = `<div class="no-phenotypes">No phenotype patterns detected in this note.</div>`;
    return;
  }
  const maxScore = phenotypes[0].score;
  el.innerHTML = phenotypes.map(p => {
    const pct = Math.round((p.score / maxScore) * 100);
    const allMatches = [
      ...p.matched_conditions.map(c => `<span class="match-tag" style="background:rgba(59,130,246,0.15);color:#93c5fd;border:1px solid #93c5fd33">${c}</span>`),
      ...p.matched_symptoms.map(s  => `<span class="match-tag" style="background:rgba(239,68,68,0.15);color:#fca5a5;border:1px solid #fca5a533">${s}</span>`),
    ].join('');
    return `
      <div class="phenotype-item" style="border-left:3px solid ${p.color}">
        <div class="phenotype-header">
          <span class="phenotype-dot" style="background:${p.color}"></span>
          <span class="phenotype-name">${p.phenotype}</span>
          <span class="phenotype-confidence" style="color:${p.color}">${p.confidence}%</span>
        </div>
        <div class="phenotype-bar-wrap">
          <div class="phenotype-bar" style="width:${pct}%;background:${p.color}"></div>
        </div>
        <div class="phenotype-matches">${allMatches}</div>
      </div>`;
  }).join('');
}
