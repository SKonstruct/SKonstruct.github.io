// Copy-to-clipboard buttons: <button data-copy="text" data-copied="Message">.
document.addEventListener('click', async (e) => {
  const b = e.target.closest('[data-copy]');
  if (!b) return;
  const label = b.textContent;
  try {
    await navigator.clipboard.writeText(b.dataset.copy);
    b.textContent = b.dataset.copied || 'Copied';
  } catch {
    b.textContent = 'Copy failed: select the URL above';
  }
  setTimeout(() => {
    b.textContent = label;
  }, 2400);
});

// Downloads: resolve the newest SKapsule APK and SKradle CI builds in the browser. Without JS or the GitHub API the
// buttons keep their links to the latest release and to the nightly.link build list.
(async () => {
  const apk = document.querySelector('[data-latest-apk]');
  const builds = document.querySelectorAll('[data-artifact]');
  const get = (url) =>
    fetch(url, { headers: { Accept: 'application/vnd.github+json' } }).then((r) => (r.ok ? r.json() : null));
  if (apk) {
    try {
      const rel = await get('https://api.github.com/repos/SKonstruct/SKapsule/releases/latest');
      const asset = rel?.assets?.find((a) => a.name.endsWith('.apk'));
      if (asset) apk.href = asset.browser_download_url;
    } catch {}
  }
  if (!builds.length) return;
  const ua = navigator.userAgent;
  const mine = /Windows/.test(ua)
    ? 'windows-x64'
    : /Mac/.test(ua)
      ? 'macos-arm64'
      : /Linux/.test(ua) && !/Android/.test(ua)
        ? 'linux-x64'
        : null;
  if (mine) {
    document.querySelectorAll('[data-os]').forEach((b) => b.classList.remove('btn--primary'));
    builds.forEach((b) => {
      const on = b.dataset.artifact === mine;
      b.classList.toggle('btn--primary', on);
      b.classList.toggle('btn--secondary', !on);
    });
  }
  try {
    const list = await get('https://api.github.com/repos/SKonstruct/SKradle/actions/artifacts?per_page=100');
    for (const b of builds) {
      const a = list?.artifacts?.find(
        (x) =>
          !x.expired &&
          x.workflow_run.head_branch === 'main' &&
          x.name.startsWith('SKradle-') &&
          x.name.endsWith('-' + b.dataset.artifact) &&
          !x.name.endsWith('-screenshots'),
      );
      if (a) b.href = `https://nightly.link/SKonstruct/SKradle/actions/runs/${a.workflow_run.id}/${a.name}.zip`;
    }
  } catch {}
})();

// Navigation: mobile sheet and the Projects menu.
(() => {
  const nav = document.querySelector('.nav');
  const toggle = document.querySelector('.nav__toggle');
  const group = document.querySelector('.nav__group');
  const btn = group?.querySelector('.nav__btn');
  toggle?.addEventListener('click', () => {
    const open = nav.classList.toggle('is-open');
    toggle.setAttribute('aria-expanded', String(open));
  });
  btn?.addEventListener('click', () => {
    const open = group.classList.toggle('is-open');
    btn.setAttribute('aria-expanded', String(open));
  });
  document.addEventListener('keydown', (e) => {
    if (e.key !== 'Escape') return;
    group?.classList.remove('is-open');
    btn?.setAttribute('aria-expanded', 'false');
    nav?.classList.remove('is-open');
    toggle?.setAttribute('aria-expanded', 'false');
  });
  document.addEventListener('click', (e) => {
    if (group && !group.contains(e.target)) {
      group.classList.remove('is-open');
      btn.setAttribute('aria-expanded', 'false');
    }
  });
})();

// Tabs: <div class="tabs"> with role=tab buttons that point at role=tabpanel ids.
document.querySelectorAll('.tabs').forEach((root) => {
  const tabs = [...root.querySelectorAll('[role="tab"]')];
  const show = (tab) => {
    tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute('aria-selected', String(on));
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute('aria-controls')).hidden = !on;
    });
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => show(t));
    t.addEventListener('keydown', (e) => {
      const next = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 }[e.key];
      if (next === undefined) return;
      e.preventDefault();
      const n = tabs[(next + tabs.length) % tabs.length];
      n.focus();
      show(n);
    });
  });
  const hash = tabs.find((t) => '#' + t.getAttribute('aria-controls') === location.hash);
  show(hash || tabs[0]);
});

// Before and after slider: a range input drives --pos.
const slider = (c) => {
  const input = c.querySelector('input');
  const set = () => c.style.setProperty('--pos', input.value + '%');
  input.addEventListener('input', set);
  set();
};
document.querySelectorAll('.compare').forEach(slider);

// Larger view of the skgfx pictures: a dialog with the same slider, and a level picker for each side of the quality
// pictures. The large file (data-full) loads when the dialog opens; the page's own picture stands in until then.
(() => {
  const compares = document.querySelectorAll('.compare');
  const levels = [...document.querySelectorAll('.quality')].map((q) => ({
    box: q,
    img: q.querySelector('img'),
    name: q.querySelector('h3').textContent,
  }));
  if (!compares.length || !window.HTMLDialogElement) return;

  const icon = (d) =>
    `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
  const expand = icon('M14 4h6v6M20 4l-7 7M10 20H4v-6M4 20l7-7');

  const dialog = document.createElement('dialog');
  dialog.className = 'viewer';
  dialog.setAttribute('aria-labelledby', 'viewer-title');
  dialog.innerHTML = `
    <div class="viewer__head">
      <h2 class="t-sub" id="viewer-title"></h2>
      <button class="viewer__close" type="button" aria-label="Close">${icon('M6 6l12 12M18 6L6 18')}</button>
    </div>
    <div class="compare">
      <img alt="" /><div class="compare__after"><img alt="" /></div>
      <span class="compare__tag compare__tag--l"></span><span class="compare__tag compare__tag--r"></span>
      <div class="compare__line" aria-hidden="true"></div>
      <input type="range" min="0" max="100" value="50" />
    </div>
    <div class="viewer__levels">
      <div class="seg" role="group" aria-label="Left picture"></div>
      <div class="seg" role="group" aria-label="Right picture"></div>
    </div>`;
  document.body.append(dialog);
  const stage = dialog.querySelector('.compare');
  const range = stage.querySelector('input');
  const pictures = stage.querySelectorAll('img');
  const tags = stage.querySelectorAll('.compare__tag');
  const picker = dialog.querySelector('.viewer__levels');
  const groups = picker.querySelectorAll('.seg');
  slider(stage);

  const put = (side, from, name) => {
    const img = pictures[side];
    const large = new Image();
    img.src = from.currentSrc || from.src;
    img.alt = from.alt;
    img.dataset.want = from.dataset.full;
    tags[side].textContent = name;
    large.src = from.dataset.full;
    large
      .decode()
      .then(() => {
        if (img.dataset.want === from.dataset.full) img.src = large.src;
      })
      .catch(() => {});
  };
  const open = (title, from, label, pos) => {
    dialog.querySelector('h2').textContent = title;
    dialog.style.setProperty('--ratio', from.getAttribute('width') / from.getAttribute('height'));
    range.setAttribute('aria-label', label);
    range.value = pos;
    range.dispatchEvent(new Event('input'));
    dialog.showModal();
    range.focus({ preventScroll: true });
  };

  compares.forEach((c) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'expand';
    b.setAttribute('aria-label', `Larger view: ${c.dataset.title}`);
    b.innerHTML = expand;
    b.addEventListener('click', () => {
      const names = c.querySelectorAll('.compare__tag');
      const input = c.querySelector('input');
      picker.hidden = true;
      c.querySelectorAll('img').forEach((img, i) => put(i, img, names[i].textContent));
      open(c.dataset.title, c.querySelector('img'), input.getAttribute('aria-label'), input.value);
    });
    c.append(b);
  });

  const pick = (side, i) => {
    put(side, levels[i].img, levels[i].name);
    [...groups[side].children].forEach((b, n) => b.setAttribute('aria-pressed', String(n === i)));
  };
  levels.forEach((level, i) => {
    groups.forEach((g, side) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.textContent = level.name;
      b.addEventListener('click', () => pick(side, i));
      g.append(b);
    });
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'quality__open';
    b.setAttribute('aria-label', `Larger view: compare ${level.name} with the other levels`);
    level.img.replaceWith(b);
    b.append(level.img);
    b.insertAdjacentHTML('beforeend', `<span class="expand">${expand}</span>`);
    b.addEventListener('click', () => {
      picker.hidden = false;
      pick(0, 0);
      pick(1, i || levels.length - 1);
      open('The Ready Room, desktop', level.img, 'Compare two quality levels', 50);
    });
  });

  dialog.querySelector('.viewer__close').addEventListener('click', () => dialog.close());
  let pressed = null;
  dialog.addEventListener('pointerdown', (e) => {
    pressed = e.target;
  });
  dialog.addEventListener('click', (e) => {
    if (e.target === dialog && pressed === dialog) dialog.close();
  });
})();

// Looping pictures rest while off screen.
const loops = document.querySelectorAll('.hero, .slides, .langs, .flow');
if ('IntersectionObserver' in window && loops.length) {
  const io = new IntersectionObserver((list) =>
    list.forEach((e) => e.target.classList.toggle('is-paused', !e.isIntersecting)),
  );
  loops.forEach((l) => io.observe(l));
}

// iPhone and iPad visitors get the iOS button as the primary one.
if (/iPhone|iPad/.test(navigator.userAgent)) {
  document.querySelectorAll('[data-os]').forEach((b) => b.classList.toggle('btn--primary', b.dataset.os === 'ios'));
}
