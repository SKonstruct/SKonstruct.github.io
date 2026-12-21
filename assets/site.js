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
document.querySelectorAll('.compare').forEach((c) => {
  const input = c.querySelector('input');
  const set = () => c.style.setProperty('--pos', input.value + '%');
  input.addEventListener('input', set);
  set();
});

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
