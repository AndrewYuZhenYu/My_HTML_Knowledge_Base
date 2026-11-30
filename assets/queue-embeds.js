window.addEventListener('message', event => {
  if (!event.data || event.data.type !== 'queue-visual-height') return;
  const frame = [...document.querySelectorAll('.queue-embed iframe')]
    .find(item => item.contentWindow === event.source);
  if (!frame) return;
  if (location.protocol !== 'file:' && event.origin !== location.origin) return;
  const height = Number(event.data.height);
  if (Number.isFinite(height) && height >= 200 && height <= 4000) {
    frame.style.height = `${Math.ceil(height)}px`;
  }
});
