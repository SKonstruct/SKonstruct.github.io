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
