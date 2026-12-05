/* ==========================================================================
   Resume builder — live preview, templates, AI help, autosave, PDF
   ========================================================================== */
(() => {
  'use strict';

  const root = document.getElementById('resumeBuilder');
  if (!root) return;

  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));
  const form = $('#rbForm');
  const sheet = $('#rbSheet');
  const stage = $('#rbStage');
  const csrf = ($('input[name="csrfmiddlewaretoken"]', root) || {}).value || '';
  const aiEnabled = root.dataset.aiEnabled === '1';
  const aiEndpoint = root.dataset.aiEndpoint;
  const STORE_KEY = 'rsn-resume-v1';

  const LIST_FIELDS = {
    experience: { label: 'Experience', fields: [
      ['role', 'Job title', 'Frontend Developer'],
      ['company', 'Company', 'Acme Pvt Ltd'],
      ['start', 'Start', 'Jan 2024', 'half'],
      ['end', 'End', 'Present', 'half'],
      ['details', 'What you did (one point per line)', '- Built…\n- Improved…', 'area'],
    ], ai: 'bullets' },
    education: { label: 'Education', fields: [
      ['degree', 'Degree', 'BS Computer Science'],
      ['school', 'School / University', 'University of Karachi'],
      ['start', 'Start', '2022', 'half'],
      ['end', 'End', '2026', 'half'],
      ['details', 'Details (optional)', 'CGPA 3.6, Dean\'s list', 'area'],
    ] },
    projects: { label: 'Project', fields: [
      ['name', 'Project name', 'Weather App'],
      ['link', 'Link (optional)', 'github.com/you/app'],
      ['details', 'Short description', 'React app that…', 'area'],
    ], ai: 'bullets' },
  };

  const empty = () => ({
    template: 'modern', accent: '#0ea5e9', photo: '',
    name: '', title: '', email: '', phone: '', location: '', website: '', linkedin: '',
    summary: '', skills: '', languages: '',
    experience: [{}], education: [{}], projects: [],
  });

  let state = empty();

  /* ---------- storage ---------- */
  const load = () => {
    try {
      const saved = JSON.parse(localStorage.getItem(STORE_KEY) || 'null');
      if (saved && typeof saved === 'object') return { ...empty(), ...saved };
    } catch (e) {}
    return null;
  };
  let saveT;
  const savedEl = $('#rbSaved');
  const save = () => {
    clearTimeout(saveT);
    saveT = setTimeout(() => {
      try {
        localStorage.setItem(STORE_KEY, JSON.stringify(state));
      } catch (e) {
        // probably the photo is too big for storage — keep everything else
        try { localStorage.setItem(STORE_KEY, JSON.stringify({ ...state, photo: '' })); } catch (err) {}
      }
      savedEl.classList.add('is-visible');
      setTimeout(() => savedEl.classList.remove('is-visible'), 1200);
    }, 400);
  };

  /* ---------- helpers ---------- */
  const esc = (s) => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const hasText = (o) => o && Object.values(o).some(v => String(v || '').trim());
  const linesToHtml = (text) => {
    const lines = String(text || '').split('\n').map(l => l.trim()).filter(Boolean);
    if (!lines.length) return '';
    const bullets = lines.filter(l => /^[-•*]\s*/.test(l));
    if (bullets.length >= Math.ceil(lines.length / 2)) {
      return '<ul>' + lines.map(l => `<li>${esc(l.replace(/^[-•*]\s*/, ''))}</li>`).join('') + '</ul>';
    }
    return lines.map(l => `<p>${esc(l)}</p>`).join('');
  };
  const prettyUrl = (u) => String(u || '').replace(/^https?:\/\/(www\.)?/, '').replace(/\/$/, '');
  const toast = (msg) => {
    const t = document.getElementById('miniToast');
    if (!t) return alert(msg);
    t.textContent = msg; t.classList.add('is-visible');
    clearTimeout(t._t); t._t = setTimeout(() => t.classList.remove('is-visible'), 2600);
  };

  /* ---------- editor: list items ---------- */
  const renderList = (name) => {
    const cfg = LIST_FIELDS[name];
    const wrap = $(`[data-list="${name}"]`);
    wrap.innerHTML = state[name].map((item, i) => `
      <div class="rb__item" data-index="${i}">
        <div class="rb__item-head">
          <span>${cfg.label} ${i + 1}</span>
          <span class="rb__item-tools">
            <button type="button" data-move="-1" aria-label="Move up" ${i === 0 ? 'disabled' : ''}>↑</button>
            <button type="button" data-move="1" aria-label="Move down" ${i === state[name].length - 1 ? 'disabled' : ''}>↓</button>
            <button type="button" class="rb__del" data-remove aria-label="Remove">✕</button>
          </span>
        </div>
        <div class="rb__grid">
          ${cfg.fields.map(([key, label, ph, kind]) => `
            <label class="rb__field ${kind === 'half' ? '' : 'rb__field--full'}">
              <span>${label}</span>
              ${kind === 'area'
                ? `<textarea rows="3" data-list-field="${key}" placeholder="${esc(ph)}">${esc(item[key] || '')}</textarea>`
                : `<input data-list-field="${key}" placeholder="${esc(ph)}" value="${esc(item[key] || '')}">`}
            </label>`).join('')}
        </div>
        ${cfg.ai ? `<button type="button" class="rb__ai" data-ai="${cfg.ai}" data-list-ai="details">✨ Write bullet points with AI</button>` : ''}
      </div>`).join('');
    setupAiButtons(wrap);
  };

  $$('[data-list]').forEach(wrap => {
    const name = wrap.dataset.list;
    wrap.addEventListener('input', e => {
      const el = e.target.closest('[data-list-field]');
      if (!el) return;
      const i = +el.closest('.rb__item').dataset.index;
      state[name][i][el.dataset.listField] = el.value;
      changed();
    });
    wrap.addEventListener('click', e => {
      const item = e.target.closest('.rb__item');
      if (!item) return;
      const i = +item.dataset.index;
      if (e.target.closest('[data-remove]')) {
        state[name].splice(i, 1);
        renderList(name); changed();
      } else if (e.target.closest('[data-move]')) {
        const d = +e.target.closest('[data-move]').dataset.move;
        const j = i + d;
        if (j < 0 || j >= state[name].length) return;
        [state[name][i], state[name][j]] = [state[name][j], state[name][i]];
        renderList(name); changed();
      }
    });
  });
  $$('[data-add]').forEach(btn => btn.addEventListener('click', () => {
    const name = btn.dataset.add;
    state[name].push({});
    renderList(name); changed();
    const last = $(`[data-list="${name}"] .rb__item:last-child input`);
    if (last) last.focus();
  }));

  /* ---------- editor: simple fields ---------- */
  form.addEventListener('input', e => {
    const el = e.target.closest('[data-field]');
    if (!el) return;
    state[el.dataset.field] = el.value;
    changed();
  });
  const fillForm = () => {
    $$('[data-field]', form).forEach(el => { el.value = state[el.dataset.field] || ''; });
    Object.keys(LIST_FIELDS).forEach(renderList);
    updatePhotoUI();
    $$('.rb__tpl').forEach(b => b.classList.toggle('is-active', b.dataset.template === state.template));
    $$('.rb__swatch').forEach(b => b.classList.toggle('is-active', b.dataset.accent === state.accent));
  };

  /* ---------- template + colour ---------- */
  $$('.rb__tpl').forEach(b => b.addEventListener('click', () => {
    state.template = b.dataset.template;
    $$('.rb__tpl').forEach(x => x.classList.toggle('is-active', x === b));
    changed();
  }));
  $$('.rb__swatch').forEach(b => b.addEventListener('click', () => {
    state.accent = b.dataset.accent;
    $$('.rb__swatch').forEach(x => x.classList.toggle('is-active', x === b));
    changed();
  }));

  /* ---------- photo (resized to keep storage small) ---------- */
  const photoInput = $('#rbPhoto');
  const photoPreview = $('#rbPhotoPreview');
  const photoRemove = $('#rbPhotoRemove');
  const updatePhotoUI = () => {
    photoPreview.style.backgroundImage = state.photo ? `url(${state.photo})` : '';
    photoPreview.textContent = state.photo ? '' : '📷';
    photoRemove.hidden = !state.photo;
  };
  photoInput.addEventListener('change', () => {
    const file = photoInput.files && photoInput.files[0];
    if (!file) return;
    if (!file.type.startsWith('image/')) { toast('Please choose an image file.'); return; }
    const reader = new FileReader();
    reader.onload = () => {
      const img = new Image();
      img.onload = () => {
        const size = 320;
        const c = document.createElement('canvas');
        c.width = c.height = size;
        const s = Math.min(img.width, img.height);
        c.getContext('2d').drawImage(img, (img.width - s) / 2, (img.height - s) / 2, s, s, 0, 0, size, size);
        state.photo = c.toDataURL('image/jpeg', 0.85);
        updatePhotoUI(); changed();
      };
      img.src = reader.result;
    };
    reader.readAsDataURL(file);
    photoInput.value = '';
  });
  photoRemove.addEventListener('click', () => { state.photo = ''; updatePhotoUI(); changed(); });

  /* ---------- preview rendering ---------- */
  const section = (title, html) => html ? `<section><h2 class="rs-h">${title}</h2>${html}</section>` : '';
  const contactHtml = () => [
    state.email && `<span>✉ ${esc(state.email)}</span>`,
    state.phone && `<span>☎ ${esc(state.phone)}</span>`,
    state.location && `<span>⌂ ${esc(state.location)}</span>`,
    state.website && `<span>🔗 ${esc(prettyUrl(state.website))}</span>`,
    state.linkedin && `<span>in ${esc(prettyUrl(state.linkedin))}</span>`,
  ].filter(Boolean).join('');
  const tags = (csv) => {
    const items = String(csv || '').split(/[,\n]/).map(s => s.trim()).filter(Boolean);
    return items.length ? `<div class="rs-tags">${items.map(s => `<span class="rs-tag">${esc(s)}</span>`).join('')}</div>` : '';
  };
  const entries = (list, titleKey, subKey) => list.filter(hasText).map(it => `
    <div class="rs-item">
      <div class="rs-item__top">
        <div><span class="rs-item__title">${esc(it[titleKey] || '')}</span>${it[subKey] ? `<span class="rs-item__sub"> · ${esc(it[subKey])}</span>` : ''}</div>
        ${(it.start || it.end) ? `<span class="rs-item__date">${esc(it.start || '')}${it.start && it.end ? ' – ' : ''}${esc(it.end || '')}</span>` : ''}
      </div>
      ${linesToHtml(it.details)}
    </div>`).join('');
  const projectEntries = () => state.projects.filter(hasText).map(p => `
    <div class="rs-item">
      <div class="rs-item__top">
        <span class="rs-item__title">${esc(p.name || '')}</span>
        ${p.link ? `<span class="rs-item__date">${esc(prettyUrl(p.link))}</span>` : ''}
      </div>
      ${linesToHtml(p.details)}
    </div>`).join('');

  const render = () => {
    sheet.className = `rb-sheet tpl-${state.template}`;
    sheet.style.setProperty('--rc', state.accent);
    const name = esc(state.name) || '<span class="rs-empty">Your Name</span>';
    const title = esc(state.title) || '<span class="rs-empty">Your job title</span>';
    const photo = state.photo ? `<img class="rs-photo" src="${state.photo}" alt="">` : '';
    const summary = state.summary ? `<p>${esc(state.summary)}</p>` : '';
    const exp = entries(state.experience, 'role', 'company');
    const edu = entries(state.education, 'degree', 'school');
    const proj = projectEntries();
    const skills = tags(state.skills);
    const langs = tags(state.languages);

    if (state.template === 'modern') {
      sheet.innerHTML = `
        <aside class="rs-side">
          ${photo}
          ${section('Contact', contactHtml() ? `<div class="rs-contact">${contactHtml()}</div>` : '')}
          ${section('Skills', skills)}
          ${section('Languages', langs)}
        </aside>
        <div class="rs-main">
          <h1 class="rs-name">${name}</h1>
          <p class="rs-title">${title}</p>
          ${section('Profile', summary)}
          ${section('Experience', exp)}
          ${section('Education', edu)}
          ${section('Projects', proj)}
        </div>`;
    } else if (state.template === 'classic') {
      sheet.innerHTML = `
        <header class="rs-head">
          ${photo}
          <h1 class="rs-name">${name}</h1>
          <p class="rs-title">${title}</p>
          <div class="rs-contact">${contactHtml()}</div>
        </header>
        ${section('Summary', summary)}
        ${section('Experience', exp)}
        ${section('Education', edu)}
        ${section('Projects', proj)}
        ${section('Skills', skills)}
        ${section('Languages', langs)}`;
    } else {
      sheet.innerHTML = `
        <header class="rs-head">
          ${photo}
          <div>
            <h1 class="rs-name">${name}</h1>
            <p class="rs-title">${title}</p>
            <div class="rs-contact">${contactHtml()}</div>
          </div>
        </header>
        ${section('About', summary)}
        ${section('Experience', exp)}
        ${section('Projects', proj)}
        <div class="rs-cols">
          <div>${section('Education', edu)}</div>
          <div>${section('Skills', skills)}${section('Languages', langs)}</div>
        </div>`;
    }
    fitPreview();
  };

  /* ---------- scale the A4 sheet to fit the preview column ---------- */
  const fitPreview = () => {
    const scale = Math.min(1, stage.clientWidth / 794);
    sheet.style.transform = `scale(${scale})`;
    stage.style.height = (sheet.offsetHeight * scale) + 'px';
  };
  if ('ResizeObserver' in window) new ResizeObserver(fitPreview).observe(stage);
  window.addEventListener('resize', fitPreview);

  /* ---------- completeness meter ---------- */
  const updateProgress = () => {
    const checks = [
      state.name, state.title, state.email, state.phone, state.location,
      state.summary && state.summary.length > 60,
      state.experience.some(hasText), state.education.some(hasText),
      String(state.skills).split(',').filter(s => s.trim()).length >= 4,
      state.projects.some(hasText) || state.languages,
    ];
    const pct = Math.round(checks.filter(Boolean).length / checks.length * 100);
    $('#rbProgress').style.width = pct + '%';
    $('#rbProgressText').textContent = pct + '%';
  };

  const changed = () => { render(); updateProgress(); save(); };

  /* ---------- AI help ---------- */
  function setupAiButtons(scope) {
    $$('[data-ai]', scope).forEach(btn => {
      if (!aiEnabled) {
        btn.disabled = true;
        btn.title = 'AI is not set up on this site yet';
      }
    });
  }
  root.addEventListener('click', async e => {
    const btn = e.target.closest('[data-ai]');
    if (!btn || btn.disabled) return;
    const item = btn.closest('.rb__item');
    let field, getText, setText;
    if (item) {
      const listName = item.closest('[data-list]').dataset.list;
      const i = +item.dataset.index;
      field = $(`[data-list-field="${btn.dataset.listAi}"]`, item);
      const it = state[listName][i];
      getText = () => [it.role || it.name, it.company, field.value].filter(Boolean).join('\n');
      setText = (v) => { field.value = v; it[btn.dataset.listAi] = v; };
    } else {
      field = $(`[data-field="${btn.dataset.target}"]`, form);
      getText = () => field.value;
      setText = (v) => { field.value = v; state[btn.dataset.target] = v; };
    }
    if (!field.value.trim()) { toast('Write a few words first — AI will polish them.'); field.focus(); return; }

    const original = btn.textContent;
    btn.classList.add('is-loading');
    btn.textContent = '✨ Writing…';
    try {
      const res = await fetch(aiEndpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf },
        credentials: 'same-origin',
        body: JSON.stringify({ task: btn.dataset.ai, text: getText(), role: state.title }),
      });
      const raw = await res.text();
      let data = {};
      try { data = JSON.parse(raw); } catch (e) {}
      if (!res.ok || !data.result) throw new Error(data.error || `AI request failed (HTTP ${res.status})`);
      setText(data.result);
      changed();
      toast('AI updated it ✓ — edit it however you like');
    } catch (err) {
      toast(err.message || 'AI is unavailable right now.');
    } finally {
      btn.classList.remove('is-loading');
      btn.textContent = original;
    }
  });

  /* ---------- toolbar actions ---------- */
  const sampleEl = document.getElementById('rbSampleData');
  $('#rbSample').addEventListener('click', () => {
    if (hasContent() && !confirm('Replace what you have typed with the example resume?')) return;
    let sample = {};
    try { sample = JSON.parse(sampleEl.textContent); } catch (e) {}
    state = { ...empty(), ...sample, template: state.template, accent: state.accent };
    if (!state.experience.length) state.experience = [{}];
    if (!state.education.length) state.education = [{}];
    fillForm(); changed();
    toast('Example loaded — edit anything!');
  });
  $('#rbClear').addEventListener('click', () => {
    if (!confirm('Clear the whole resume? This cannot be undone.')) return;
    state = { ...empty(), template: state.template, accent: state.accent };
    fillForm(); changed();
  });
  const hasContent = () => ['name', 'title', 'summary', 'skills'].some(k => String(state[k] || '').trim()) ||
    state.experience.some(hasText);

  const printResume = () => {
    document.querySelectorAll('.rb-print').forEach(n => n.remove());
    const wrap = document.createElement('div');
    wrap.className = 'rb-print';
    const clone = sheet.cloneNode(true);
    clone.removeAttribute('id');
    clone.style.transform = 'none';
    wrap.appendChild(clone);
    document.body.appendChild(wrap);
  };
  window.addEventListener('beforeprint', printResume);
  window.addEventListener('afterprint', () => document.querySelectorAll('.rb-print').forEach(n => n.remove()));
  $('#rbPdf').addEventListener('click', () => {
    if (!state.name.trim()) { toast('Add your name first.'); $('[data-field="name"]').focus(); return; }
    const oldTitle = document.title;
    document.title = (state.name.trim().replace(/\s+/g, '_') || 'Resume') + '_CV';   // becomes the PDF file name
    toast('Choose "Save as PDF" in the print window');
    setTimeout(() => { window.print(); document.title = oldTitle; }, 250);
  });

  $('#rbExport').addEventListener('click', () => {
    const blob = new Blob([JSON.stringify(state, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = (state.name.trim().replace(/\s+/g, '_') || 'resume') + '_backup.json';
    document.body.appendChild(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 1000);
  });
  $('#rbImport').addEventListener('change', e => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const data = JSON.parse(reader.result);
        if (!data || typeof data !== 'object') throw new Error();
        state = { ...empty(), ...data };
        ['experience', 'education', 'projects'].forEach(k => { if (!Array.isArray(state[k])) state[k] = []; });
        fillForm(); changed();
        toast('Backup loaded ✓');
      } catch (err) { toast('That file is not a valid resume backup.'); }
    };
    reader.readAsText(file);
    e.target.value = '';
  });

  /* ---------- init ---------- */
  state = load() || empty();
  fillForm();
  setupAiButtons(document);
  render();
  updateProgress();
})();
