/* ==========================================================================
   RSN AI assistant — floating chat widget
   Talks to /api/chat/ (Django → Gemini). History lives in sessionStorage.
   ========================================================================== */
(() => {
  'use strict';

  const chat = document.getElementById('chat');
  if (!chat) return;

  const $ = (id) => document.getElementById(id);
  const fab = $('chatFab');
  const panel = $('chatPanel');
  const body = $('chatBody');
  const form = $('chatForm');
  const input = $('chatInput');
  const sendBtn = $('chatSend');
  const suggest = $('chatSuggest');
  const badge = $('chatBadge');
  const teaser = $('chatTeaser');
  const statusEl = $('chatStatus');
  const endpoint = chat.dataset.endpoint;
  const csrf = (panel.querySelector('input[name="csrfmiddlewaretoken"]') || {}).value || '';

  const STORE_KEY = 'rsn-chat-v1';
  const GREETING = "Hi! 👋 I'm **RSN Assistant**, an AI that knows all about Salman's work.\n\nAsk me about his **projects**, **skills**, **experience** — or how to **hire him**.";

  let history = [];
  let busy = false;

  /* ---------- storage (never let it break the widget) ---------- */
  const store = {
    get(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} },
    del(k) { try { sessionStorage.removeItem(k); } catch (e) {} },
  };
  const save = () => store.set(STORE_KEY, JSON.stringify(history.slice(-30)));

  /* ---------- tiny, safe markdown ---------- */
  const escapeHtml = (s) => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const safeUrl = (u) => /^(https?:\/\/|\/(?!\/)|#|mailto:)/i.test(u) ? u : '#';
  const inline = (s) => s
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<em>$2</em>')
    .replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, text, url) => {
      const href = safeUrl(url.replace(/&amp;/g, '&'));
      const ext = /^https?:/i.test(href) && !href.startsWith(location.origin);
      return `<a href="${escapeHtml(href)}"${ext ? ' target="_blank" rel="noopener"' : ''}>${text}</a>`;
    });
  const renderMarkdown = (text) => {
    const lines = escapeHtml(String(text)).split('\n');
    let html = '', list = null;
    const closeList = () => { if (list) { html += `</${list}>`; list = null; } };
    lines.forEach(raw => {
      const line = raw.trim();
      const ul = line.match(/^[-*•]\s+(.*)/);
      const ol = line.match(/^\d+[.)]\s+(.*)/);
      if (ul || ol) {
        const type = ul ? 'ul' : 'ol';
        if (list !== type) { closeList(); html += `<${type}>`; list = type; }
        html += `<li>${inline((ul || ol)[1])}</li>`;
      } else if (!line) {
        closeList();
      } else {
        closeList();
        html += `<p>${inline(line)}</p>`;
      }
    });
    closeList();
    return html;
  };

  /* ---------- rendering ---------- */
  const scrollDown = () => { body.scrollTop = body.scrollHeight; };
  const addBubble = (role, text, extraClass = '') => {
    const el = document.createElement('div');
    el.className = `msg msg--${role === 'user' ? 'user' : 'bot'} ${extraClass}`.trim();
    if (role === 'user') el.textContent = text;
    else el.innerHTML = renderMarkdown(text);
    body.appendChild(el);
    scrollDown();
    return el;
  };
  const showTyping = () => {
    const el = document.createElement('div');
    el.className = 'msg msg--bot typing';
    el.setAttribute('aria-label', 'Assistant is typing');
    el.innerHTML = '<span></span><span></span><span></span>';
    body.appendChild(el);
    scrollDown();
    return el;
  };
  const renderAll = () => {
    body.innerHTML = '';
    addBubble('bot', GREETING);
    history.forEach(m => addBubble(m.role === 'user' ? 'user' : 'bot', m.text));
    suggest.hidden = history.length > 0;
  };

  /* ---------- open / close ---------- */
  const isOpen = () => !panel.hidden;
  const open = () => {
    panel.hidden = false;
    chat.classList.add('is-open');
    fab.setAttribute('aria-expanded', 'true');
    fab.setAttribute('aria-label', 'Close AI assistant');
    badge.classList.add('is-hidden');
    teaser.hidden = true;
    store.set('rsn-chat-seen', '1');
    scrollDown();
    setTimeout(() => input.focus(), 60);
  };
  const close = () => {
    panel.hidden = true;
    chat.classList.remove('is-open');
    fab.setAttribute('aria-expanded', 'false');
    fab.setAttribute('aria-label', 'Open AI assistant');
    fab.focus();
  };
  fab.addEventListener('click', () => (isOpen() ? close() : open()));
  $('chatClose').addEventListener('click', close);
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && isOpen()) close(); });
  document.addEventListener('rsn:open-chat', open);

  $('chatReset').addEventListener('click', () => {
    history = [];
    store.del(STORE_KEY);
    renderAll();
    input.focus();
  });

  /* ---------- teaser bubble after a few seconds (once per session) ---------- */
  if (!store.get('rsn-chat-seen')) {
    setTimeout(() => { if (!isOpen()) teaser.hidden = false; }, 6000);
  } else {
    badge.classList.add('is-hidden');
  }
  $('chatTeaserClose').addEventListener('click', (e) => { e.stopPropagation(); teaser.hidden = true; store.set('rsn-chat-seen', '1'); });
  teaser.addEventListener('click', open);

  /* ---------- input behaviour ---------- */
  const autosize = () => { input.style.height = 'auto'; input.style.height = Math.min(input.scrollHeight, 110) + 'px'; };
  const updateSend = () => { sendBtn.disabled = busy || !input.value.trim(); };
  input.addEventListener('input', () => { autosize(); updateSend(); });
  input.addEventListener('keydown', e => {
    if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event('submit', { cancelable: true })); }
  });
  suggest.addEventListener('click', e => {
    const b = e.target.closest('button');
    if (!b) return;
    input.value = b.textContent;
    form.requestSubmit ? form.requestSubmit() : form.dispatchEvent(new Event('submit', { cancelable: true }));
  });

  /* ---------- send ---------- */
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const text = input.value.trim();
    if (!text || busy) return;

    busy = true;
    input.value = ''; autosize(); updateSend();
    suggest.hidden = true;
    history.push({ role: 'user', text });
    addBubble('user', text);
    save();
    const typing = showTyping();
    statusEl.textContent = 'typing…';

    try {
      const res = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'X-CSRFToken': csrf },
        credentials: 'same-origin',
        body: JSON.stringify({ messages: history.slice(-12) }),
      });
      const raw = await res.text();
      let data = {};
      try { data = JSON.parse(raw); } catch (e) { /* server sent an HTML error page */ }
      typing.remove();
      if (!res.ok || !data.reply) {
        console.error('[RSN chat] server error', res.status, raw.slice(0, 300));
        throw new Error(data.error || `HTTP ${res.status}`);
      }
      history.push({ role: 'bot', text: data.reply });
      addBubble('bot', data.reply);
      save();
      statusEl.textContent = data.source === 'offline' ? 'Offline mode · basic answers' : 'AI · usually replies instantly';
    } catch (err) {
      typing.remove();
      history.pop(); // let them retry the same question
      save();
      console.error('[RSN chat]', err);
      addBubble('bot', `Sorry, I couldn't reach the server just now (${String(err.message || err).slice(0, 60)}). Please try again — or message Salman on [WhatsApp](https://wa.me/923710282405).`, 'msg--error');
      statusEl.textContent = 'Connection problem';
      input.value = text; autosize();
    } finally {
      busy = false;
      updateSend();
      input.focus();
    }
  });

  /* ---------- init ---------- */
  try { history = JSON.parse(store.get(STORE_KEY) || '[]').filter(m => m && m.text); } catch (e) { history = []; }
  renderAll();
  updateSend();
})();
