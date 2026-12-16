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
