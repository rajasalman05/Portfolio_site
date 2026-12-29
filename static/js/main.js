/* ==========================================================================
   RSN PORTFOLIO — interactions & animations
   ========================================================================== */
(() => {
  'use strict';

  const root = document.documentElement;
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const finePointer = window.matchMedia('(pointer: fine)').matches;
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));

  /* ---------- Theme toggle ---------- */
  const toggleTheme = () => {
    const toLight = root.getAttribute('data-theme') !== 'light';
    if (toLight) root.setAttribute('data-theme', 'light');
    else root.removeAttribute('data-theme');
    try { localStorage.setItem('theme', toLight ? 'light' : 'dark'); } catch (e) {}
  };
  const themeToggle = $('#themeToggle');
  if (themeToggle) themeToggle.addEventListener('click', toggleTheme);

  /* ---------- Mobile menu ---------- */
  const menuToggle = $('#menuToggle');
  const navLinks = $('#navLinks');
  const setMenu = (open) => {
    navLinks.classList.toggle('is-open', open);
    menuToggle.setAttribute('aria-expanded', String(open));
    menuToggle.setAttribute('aria-label', open ? 'Close menu' : 'Open menu');
  };
  if (menuToggle && navLinks) {
    menuToggle.addEventListener('click', () => setMenu(!navLinks.classList.contains('is-open')));
    $$('a', navLinks).forEach(a => a.addEventListener('click', () => setMenu(false)));
    document.addEventListener('keydown', e => { if (e.key === 'Escape') setMenu(false); });
    document.addEventListener('click', e => {
      if (navLinks.classList.contains('is-open') && !navLinks.contains(e.target) && !menuToggle.contains(e.target)) setMenu(false);
    });
  }

  /* ---------- Navbar state + scroll progress ---------- */
  const navbar = $('#navbar');
  const progress = $('#scrollProgress');
  let lastY = window.scrollY;
  let ticking = false;
  const onScroll = () => {
    const y = window.scrollY;
    const max = document.documentElement.scrollHeight - window.innerHeight;
    if (progress) progress.style.transform = `scaleX(${max > 0 ? y / max : 0})`;
    if (navbar) {
      navbar.classList.toggle('is-scrolled', y > 20);
      const menuOpen = navLinks && navLinks.classList.contains('is-open');
      navbar.classList.toggle('is-hidden', !menuOpen && y > 400 && y > lastY + 4);
      if (y < lastY - 4) navbar.classList.remove('is-hidden');
    }
    lastY = y;
    ticking = false;
  };
  window.addEventListener('scroll', () => {
    if (!ticking) { requestAnimationFrame(onScroll); ticking = true; }
  }, { passive: true });
  onScroll();

  /* ---------- Active nav link ---------- */
  const navMap = new Map($$('[data-section]').map(a => [a.dataset.section, a]));
  const sections = [...navMap.keys()].map(id => document.getElementById(id)).filter(Boolean);
  if (sections.length) {
    const sectionObs = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          navMap.forEach(a => a.classList.remove('is-active'));
          const link = navMap.get(entry.target.id);
          if (link) link.classList.add('is-active');
        }
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    sections.forEach(s => sectionObs.observe(s));
  }

  /* ---------- Scroll reveal ---------- */
  const revealEls = $$('.reveal');
  if (reduceMotion || !('IntersectionObserver' in window)) {
    revealEls.forEach(el => el.classList.add('is-visible'));
  } else {
    const revealObs = new IntersectionObserver(entries => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          entry.target.classList.add('is-visible');
          revealObs.unobserve(entry.target);
        }
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    revealEls.forEach(el => revealObs.observe(el));
  }

  /* ---------- Skill bars ---------- */
  const barObs = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (!entry.isIntersecting) return;
      const el = entry.target;
      el.style.width = Math.min(100, parseInt(el.dataset.width, 10) || 0) + '%';
      barObs.unobserve(el);
    });
  }, { threshold: 0.4 });
  $$('.skill__fill').forEach(b => barObs.observe(b));

  /* ---------- Counters ---------- */
  const animateCount = (el) => {
    const target = parseInt(el.dataset.count, 10) || 0;
    if (reduceMotion || target === 0) { el.textContent = target; return; }
    const duration = 1600;
    const start = performance.now();
    const step = (now) => {
      const p = Math.min((now - start) / duration, 1);
      const eased = 1 - Math.pow(1 - p, 4);
      el.textContent = Math.round(target * eased);
      if (p < 1) requestAnimationFrame(step);
    };
    requestAnimationFrame(step);
  };
  const countObs = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) { animateCount(entry.target); countObs.unobserve(entry.target); }
    });
  }, { threshold: 0.6 });
  $$('[data-count]').forEach(el => countObs.observe(el));

  /* ---------- Typing roles ---------- */
  const typedEl = $('#typedRole');
  if (typedEl) {
    const roles = (typedEl.dataset.roles || 'Full-Stack Developer').split('|').map(r => r.trim()).filter(Boolean);
    if (reduceMotion) {
      typedEl.textContent = roles[0];
    } else {
      let ri = 0, ci = 0, deleting = false;
      const tick = () => {
        const word = roles[ri];
        ci += deleting ? -1 : 1;
        typedEl.textContent = word.slice(0, ci);
        let delay = deleting ? 40 : 80 + Math.random() * 50;
        if (!deleting && ci === word.length) { deleting = true; delay = 1600; }
        else if (deleting && ci === 0) { deleting = false; ri = (ri + 1) % roles.length; delay = 350; }
        setTimeout(tick, delay);
      };
      setTimeout(tick, 700);
    }
  }

  /* ---------- Card spotlight (mouse-follow glow) ---------- */
  if (finePointer) {
    document.addEventListener('pointermove', e => {
      const card = e.target.closest && e.target.closest('.spotlight');
      if (!card) return;
      const r = card.getBoundingClientRect();
      card.style.setProperty('--mx', `${e.clientX - r.left}px`);
      card.style.setProperty('--my', `${e.clientY - r.top}px`);
    }, { passive: true });
  }

  /* ---------- 3D tilt ---------- */
  if (finePointer && !reduceMotion) {
    $$('.tilt').forEach(el => {
      const max = el.classList.contains('avatar-frame') ? 10 : 5;
      el.addEventListener('pointermove', e => {
        const r = el.getBoundingClientRect();
        const x = (e.clientX - r.left) / r.width - 0.5;
        const y = (e.clientY - r.top) / r.height - 0.5;
        el.style.transition = 'transform .1s linear';
        el.style.transform = `perspective(900px) rotateX(${(-y * max).toFixed(2)}deg) rotateY(${(x * max).toFixed(2)}deg) translateY(-4px)`;
      });
      el.addEventListener('pointerleave', () => {
        el.style.transition = 'transform .7s cubic-bezier(.22,1,.36,1)';
        el.style.transform = '';
      });
    });
  }

  /* ---------- Magnetic buttons ---------- */
  if (finePointer && !reduceMotion) {
    $$('.magnetic').forEach(btn => {
      btn.addEventListener('pointermove', e => {
        const r = btn.getBoundingClientRect();
        const x = e.clientX - r.left - r.width / 2;
        const y = e.clientY - r.top - r.height / 2;
        btn.style.transform = `translate(${x * 0.18}px, ${y * 0.3}px)`;
      });
      btn.addEventListener('pointerleave', () => { btn.style.transform = ''; });
    });
  }

  /* ---------- Hero particle network ---------- */
  const canvas = $('#heroCanvas');
  if (canvas && !reduceMotion) {
    const ctx = canvas.getContext('2d');
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    let w = 0, h = 0, particles = [], running = true, rafId = null;
    const mouse = { x: -9999, y: -9999 };

    const color = () => getComputedStyle(root).getPropertyValue('--accent').trim() || '#38bdf8';
    const hexToRgb = (hex) => {
      const m = hex.replace('#', '').match(/.{2}/g);
      return m ? m.map(v => parseInt(v, 16)).join(',') : '56,189,248';
    };
    let rgb = hexToRgb(color());
    new MutationObserver(() => { rgb = hexToRgb(color()); }).observe(root, { attributes: true, attributeFilter: ['data-theme'] });

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      w = rect.width; h = rect.height;
      canvas.width = w * dpr; canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const count = Math.min(90, Math.floor((w * h) / 16000));
      particles = Array.from({ length: count }, () => ({
        x: Math.random() * w, y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.35, vy: (Math.random() - 0.5) * 0.35,
        r: Math.random() * 1.6 + 0.6,
      }));
    };

    const LINK = 130;
    const draw = () => {
      ctx.clearRect(0, 0, w, h);
      for (let i = 0; i < particles.length; i++) {
        const p = particles[i];
        p.x += p.vx; p.y += p.vy;
        if (p.x < 0 || p.x > w) p.vx *= -1;
        if (p.y < 0 || p.y > h) p.vy *= -1;

        const dxm = p.x - mouse.x, dym = p.y - mouse.y;
        const dm = Math.hypot(dxm, dym);
        if (dm < 140) { p.x += dxm / dm * 0.8; p.y += dym / dm * 0.8; }

        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(${rgb},0.7)`;
        ctx.fill();

        for (let j = i + 1; j < particles.length; j++) {
          const q = particles[j];
          const d = Math.hypot(p.x - q.x, p.y - q.y);
          if (d < LINK) {
            ctx.strokeStyle = `rgba(${rgb},${(1 - d / LINK) * 0.22})`;
            ctx.lineWidth = 1;
            ctx.beginPath(); ctx.moveTo(p.x, p.y); ctx.lineTo(q.x, q.y); ctx.stroke();
          }
        }
      }
      if (running) rafId = requestAnimationFrame(draw);
    };

    const hero = canvas.parentElement;
    hero.addEventListener('pointermove', e => {
      const r = canvas.getBoundingClientRect();
      mouse.x = e.clientX - r.left; mouse.y = e.clientY - r.top;
    });
    hero.addEventListener('pointerleave', () => { mouse.x = mouse.y = -9999; });

    // pause when hero is off-screen or tab hidden (saves battery)
    const visObs = new IntersectionObserver(([entry]) => {
      running = entry.isIntersecting && !document.hidden;
      if (running && !rafId) rafId = requestAnimationFrame(draw);
      if (!running && rafId) { cancelAnimationFrame(rafId); rafId = null; }
    });
    visObs.observe(hero);
    document.addEventListener('visibilitychange', () => {
      if (document.hidden && rafId) { cancelAnimationFrame(rafId); rafId = null; running = false; }
      else if (!document.hidden && !rafId && hero.getBoundingClientRect().bottom > 0) { running = true; rafId = requestAnimationFrame(draw); }
    });

    let resizeT;
    window.addEventListener('resize', () => { clearTimeout(resizeT); resizeT = setTimeout(resize, 150); });
    resize();
  }

  /* ---------- Toasts ---------- */
  $$('.toast').forEach((toast, i) => {
    const close = () => {
      toast.classList.add('is-leaving');
      toast.addEventListener('animationend', () => toast.remove(), { once: true });
    };
    $('.toast__close', toast)?.addEventListener('click', close);
    setTimeout(close, 6000 + i * 500);
  });

  /* ---------- Contact form loading state ---------- */
  const form = $('.contact-form');
  if (form) {
    form.addEventListener('submit', () => {
      const btn = $('#contactSubmit');
      if (!btn) return;
      btn.classList.add('is-loading');
      const label = $('.btn__label', btn);
      if (label) label.textContent = 'Sending…';
    });
  }

  /* ==========================================================================
     NEW FEATURES
     ========================================================================== */

  const isTyping = (el) => el && (el.tagName === 'INPUT' || el.tagName === 'TEXTAREA' || el.isContentEditable);

  /* ---------- Mini toast + clipboard ---------- */
  const miniToast = $('#miniToast');
  let miniT;
  const showMini = (msg) => {
    if (!miniToast) return;
    miniToast.textContent = msg;
    miniToast.classList.add('is-visible');
    clearTimeout(miniT);
    miniT = setTimeout(() => miniToast.classList.remove('is-visible'), 2200);
  };
  const copyText = async (text) => {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch (e) {
      // fallback for older browsers / non-https
      const ta = document.createElement('textarea');
      ta.value = text; ta.style.position = 'fixed'; ta.style.opacity = '0';
      document.body.appendChild(ta); ta.select();
      let ok = false;
      try { ok = document.execCommand('copy'); } catch (err) {}
      ta.remove();
      return ok;
    }
  };
  $$('[data-copy]').forEach(btn => {
    btn.addEventListener('click', async () => {
      const ok = await copyText(btn.dataset.copy);
      showMini(ok ? (btn.dataset.copyMsg || 'Copied to clipboard ✓') : 'Could not copy — please copy manually');
      if (ok) {
        btn.classList.add('is-done');
        setTimeout(() => btn.classList.remove('is-done'), 1600);
      }
    });
  });

  /* ---------- Command palette ---------- */
  const palette = $('#palette');
  if (palette) {
    const input = $('#paletteInput');
    const items = $$('.palette__item', palette);
    const groups = $$('.palette__group', palette);
    const emptyEl = $('.palette__empty', palette);
    let visible = items;
    let active = 0;
    let lastFocus = null;

    const setActive = (i) => {
      if (!visible.length) return;
      active = (i + visible.length) % visible.length;
      items.forEach(it => it.classList.remove('is-active'));
      visible[active].classList.add('is-active');
      visible[active].scrollIntoView({ block: 'nearest' });
    };

    const filter = () => {
      const q = input.value.trim().toLowerCase();
      const terms = q.split(/\s+/).filter(Boolean);
      visible = items.filter(it => {
        const hay = (it.textContent + ' ' + (it.dataset.keywords || '')).toLowerCase();
        const show = terms.every(t => hay.includes(t));
        it.hidden = !show;
        return show;
      });
      // hide group headings with no visible items after them
      groups.forEach(g => {
        let n = g.nextElementSibling, any = false;
        while (n && !n.classList.contains('palette__group')) {
          if (n.classList.contains('palette__item') && !n.hidden) { any = true; break; }
          n = n.nextElementSibling;
        }
        g.hidden = !any;
      });
      emptyEl.hidden = visible.length > 0;
      setActive(0);
    };

    const open = () => {
      lastFocus = document.activeElement;
      palette.hidden = false;
      document.body.style.overflow = 'hidden';
      input.value = '';
      filter();
      requestAnimationFrame(() => input.focus());
    };
    const close = () => {
      palette.hidden = true;
      document.body.style.overflow = '';
      if (lastFocus && lastFocus.focus) lastFocus.focus();
    };

    const run = (it) => {
      if (!it) return;
      const action = it.dataset.action;
      if (action === 'theme') { toggleTheme(); close(); return; }
      if (action === 'chat') { close(); document.dispatchEvent(new CustomEvent('rsn:open-chat')); return; }
      if (action === 'copy') {
        copyText(it.dataset.value).then(ok => showMini(ok ? 'Email copied ✓' : 'Could not copy'));
        close(); return;
      }
      const href = it.dataset.href;
      if (!href) return;
      close();
      if ('download' in it.dataset) {
        const a = document.createElement('a'); a.href = href; a.download = ''; document.body.appendChild(a); a.click(); a.remove();
      } else if ('external' in it.dataset) {
        window.open(href, '_blank', 'noopener');
      } else {
        window.location.href = href;
      }
    };

    input.addEventListener('input', filter);
    input.addEventListener('keydown', e => {
      if (e.key === 'ArrowDown') { e.preventDefault(); setActive(active + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); setActive(active - 1); }
      else if (e.key === 'Enter') { e.preventDefault(); run(visible[active]); }
      else if (e.key === 'Escape') { e.preventDefault(); close(); }
      else if (e.key === 'Tab') { e.preventDefault(); setActive(active + (e.shiftKey ? -1 : 1)); }
    });
    items.forEach(it => {
      it.addEventListener('click', () => run(it));
      it.addEventListener('mousemove', () => { const i = visible.indexOf(it); if (i !== active && i > -1) setActive(i); });
    });
    $$('[data-close]', palette).forEach(el => el.addEventListener('click', close));
    $$('#paletteOpen, [data-open-palette]').forEach(b => b.addEventListener('click', open));

    document.addEventListener('keydown', e => {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
        e.preventDefault();
        palette.hidden ? open() : close();
      } else if (e.key === '/' && palette.hidden && !isTyping(document.activeElement)) {
        e.preventDefault(); open();
      } else if (e.key.toLowerCase() === 't' && !e.ctrlKey && !e.metaKey && !e.altKey && palette.hidden && !isTyping(document.activeElement)) {
        toggleTheme();
      }
    });
  }

  /* ---------- Project filters ---------- */
  const filterBar = $('#projectFilters');
  const projectCards = $$('#projectGrid .project');
  if (filterBar && projectCards.length) {
    const counts = new Map();
    projectCards.forEach(c => (c.dataset.tech || '').split('|').map(t => t.trim()).filter(Boolean)
      .forEach(t => counts.set(t, (counts.get(t) || 0) + 1)));
    // show techs used in 1+ projects, most common first, max 8
    [...counts.entries()].sort((a, b) => b[1] - a[1] || a[0].localeCompare(b[0])).slice(0, 8)
      .forEach(([tech, n]) => {
        const b = document.createElement('button');
        b.type = 'button'; b.className = 'filter'; b.dataset.filter = tech;
        b.innerHTML = `${tech.replace(/[<>&"]/g, '')} <span class="filter__count">${n}</span>`;
        filterBar.appendChild(b);
      });
    const emptyNote = $('#filterEmpty');
    filterBar.addEventListener('click', e => {
      const btn = e.target.closest('.filter');
      if (!btn) return;
      $$('.filter', filterBar).forEach(f => f.classList.toggle('is-active', f === btn));
      const f = btn.dataset.filter;
      let shown = 0;
      projectCards.forEach(card => {
        const techs = (card.dataset.tech || '').split('|').map(t => t.trim());
        const match = f === 'all' || techs.includes(f);
        card.classList.toggle('is-filtered-out', !match);
        card.classList.remove('is-filtering-in');
        if (match) {
          shown++;
          card.classList.add('is-visible');
          void card.offsetWidth; // restart animation
          card.classList.add('is-filtering-in');
        }
      });
      if (emptyNote) emptyNote.hidden = shown > 0;
    });
  }

  /* ---------- Blog search ---------- */
  const blogSearch = $('#blogSearch');
  if (blogSearch) {
    const cards = $$('#blogGrid .post-card');
    const empty = $('#blogEmpty');
    blogSearch.addEventListener('input', () => {
      const terms = blogSearch.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
      let shown = 0;
      cards.forEach(c => {
        const ok = terms.every(t => (c.dataset.search || '').includes(t));
        c.classList.toggle('is-hidden', !ok);
        if (ok) shown++;
      });
      if (empty) empty.hidden = shown > 0;
    });
  }

  /* ---------- Message character counter ---------- */
  const msgInput = $('#messageInput');
  const msgCount = $('#messageCount');
  if (msgInput && msgCount) {
    const max = parseInt(msgInput.getAttribute('maxlength'), 10) || 2000;
    const update = () => {
      const n = msgInput.value.length;
      msgCount.textContent = `${n} / ${max}`;
      msgCount.classList.toggle('is-near', n > max * 0.9);
    };
    msgInput.addEventListener('input', update);
    update();
  }

  /* ---------- Back-to-top with progress ring ---------- */
  const toTop = $('#toTop');
  const ring = $('#toTopProgress');
  if (toTop) {
    const CIRC = 2 * Math.PI * 21;
    const updateTop = () => {
      const y = window.scrollY;
      const max = document.documentElement.scrollHeight - window.innerHeight;
      toTop.classList.toggle('is-visible', y > 600);
      if (ring) ring.style.strokeDashoffset = String(CIRC - (max > 0 ? y / max : 0) * CIRC);
    };
    window.addEventListener('scroll', updateTop, { passive: true });
    updateTop();
    toTop.addEventListener('click', () => window.scrollTo({ top: 0, behavior: reduceMotion ? 'auto' : 'smooth' }));
  }

  /* ---------- Easter egg: Konami code → matrix rain ---------- */
  const konami = ['arrowup', 'arrowup', 'arrowdown', 'arrowdown', 'arrowleft', 'arrowright', 'arrowleft', 'arrowright', 'b', 'a'];
  let kPos = 0;
  document.addEventListener('keydown', e => {
    if (isTyping(document.activeElement)) return;
    const k = e.key.toLowerCase();
    kPos = k === konami[kPos] ? kPos + 1 : (k === konami[0] ? 1 : 0);
    if (kPos === konami.length) { kPos = 0; startMatrix(); }
  });
  function startMatrix() {
    if ($('.matrix-egg')) return;
    const c = document.createElement('canvas');
    c.className = 'matrix-egg';
    const msg = document.createElement('div');
    msg.className = 'matrix-egg__msg';
    msg.innerHTML = 'You found the secret 🎉<br>Wake up, Neo… — click or Esc to exit';
    document.body.append(c, msg);
    const ctx = c.getContext('2d');
    c.width = window.innerWidth; c.height = window.innerHeight;
    const chars = 'アイウエオカキクケコサシスセソ01RSNPYTHONDJANGO';
    const size = 16;
    const drops = Array(Math.ceil(c.width / size)).fill(0).map(() => Math.random() * -50);
    const iv = setInterval(() => {
      ctx.fillStyle = 'rgba(0,0,0,0.06)';
      ctx.fillRect(0, 0, c.width, c.height);
      ctx.fillStyle = '#22c55e';
      ctx.font = size + 'px monospace';
      drops.forEach((y, i) => {
        ctx.fillText(chars[Math.floor(Math.random() * chars.length)], i * size, y * size);
        drops[i] = (y * size > c.height && Math.random() > 0.975) ? 0 : y + 1;
      });
    }, 40);
    const stop = () => { clearInterval(iv); c.remove(); msg.remove(); document.removeEventListener('keydown', onKey); };
    const onKey = (e) => { if (e.key === 'Escape') stop(); };
    c.addEventListener('click', stop);
    document.addEventListener('keydown', onKey);
    setTimeout(stop, 12000);
  }

  // Friendly hello for developers who open the console
  console.log('%c👋 Hi there, fellow developer!', 'font-size:16px;font-weight:bold;color:#38bdf8');
  console.log('%cBuilt by Raja Salman Nadeem with Django + vanilla JS. Press Ctrl+K to search — and try the Konami code 😉', 'color:#94a3b8');
})();

/* ---------- Studio hero: type the intro into the "Typing" box ---------- */
(() => {
  const el = document.getElementById('heroTyped');
  if (!el || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const full = el.textContent.trim();
  el.setAttribute('aria-label', full);
  const caret = document.createElement('span');
  caret.className = 'caret-bar';
  caret.setAttribute('aria-hidden', 'true');
  const text = document.createElement('span');
  text.setAttribute('aria-hidden', 'true');
  el.textContent = '';
  el.append(text, caret);
  let i = 0;
  const step = () => {
    i += 1;
    text.textContent = full.slice(0, i);
    if (i < full.length) setTimeout(step, full[i - 1] === ' ' ? 45 : 28 + Math.random() * 40);
  };
  setTimeout(step, 700);
})();

/* ---------- Loading intro: count 0 → 100 then slide away ---------- */
(() => {
  const root = document.documentElement;
  const screen = document.getElementById('introScreen');
  if (!root.classList.contains('intro') || !screen) return;
  const num = document.getElementById('introCount');
  const bar = document.getElementById('introBar');
  const start = performance.now();
  const DURATION = 1000;
  const tick = (now) => {
    const p = Math.min((now - start) / DURATION, 1);
    const eased = 1 - Math.pow(1 - p, 3);
    num.textContent = Math.round(eased * 100);
    bar.style.width = (eased * 100) + '%';
    if (p < 1) return requestAnimationFrame(tick);
    screen.classList.add('is-done');
    root.classList.add('intro-done');
    setTimeout(() => screen.remove(), 900);
  };
  requestAnimationFrame(tick);
})();

/* ---------- Hero: soft 3D tilt / parallax that follows the mouse ---------- */
(() => {
  const hero = document.querySelector('.studio-hero');
  if (!hero || window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  if (!window.matchMedia('(hover: hover) and (pointer: fine)').matches) return; // laptops only
  let tx = 0, ty = 0, x = 0, y = 0, raf = null;
  const loop = () => {
    x += (tx - x) * 0.08; y += (ty - y) * 0.08;
    hero.style.setProperty('--mx', x.toFixed(3));
    hero.style.setProperty('--my', y.toFixed(3));
    raf = (Math.abs(tx - x) > 0.001 || Math.abs(ty - y) > 0.001) ? requestAnimationFrame(loop) : null;
  };
  const kick = () => { if (!raf) raf = requestAnimationFrame(loop); };
  hero.addEventListener('pointermove', (e) => {
    const r = hero.getBoundingClientRect();
    tx = ((e.clientX - r.left) / r.width) * 2 - 1;
    ty = ((e.clientY - r.top) / r.height) * 2 - 1;
    kick();
  });
  hero.addEventListener('pointerleave', () => { tx = 0; ty = 0; kick(); });
})();

/* ---------- Section titles: letters scramble into place on scroll ---------- */
(() => {
  const titles = document.querySelectorAll('.section__title');
  if (!titles.length || !('IntersectionObserver' in window)) return;
  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/#<>_';
  const scramble = (el) => {
    el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim());
    const walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    const nodes = [];
    while (walker.nextNode()) if (walker.currentNode.nodeValue.trim()) nodes.push(walker.currentNode);
    const finals = nodes.map(n => n.nodeValue);
    const total = finals.reduce((a, t) => a + t.length, 0);
    const DURATION = 800;
    const start = performance.now();
    const frame = (now) => {
      const p = Math.min((now - start) / DURATION, 1);
      let revealed = Math.floor(p * total);
      nodes.forEach((n, k) => {
        const t = finals[k];
        let out = '';
        for (let i = 0; i < t.length; i++) {
          if (revealed > 0 || t[i] === ' ' || t[i] === '\n') { out += t[i]; }
          else { out += CHARS[(Math.random() * CHARS.length) | 0]; }
          if (revealed > 0) revealed--;
        }
        n.nodeValue = out;
      });
      if (p < 1) requestAnimationFrame(frame);
      else nodes.forEach((n, k) => { n.nodeValue = finals[k]; });
    };
    requestAnimationFrame(frame);
  };
  const obs = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      obs.unobserve(entry.target);
      scramble(entry.target);
    });
  }, { threshold: 0.5 });
  titles.forEach(t => obs.observe(t));
})();
