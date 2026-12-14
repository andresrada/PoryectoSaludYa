// Preferencia visual accesible: ampliar y restaurar el tamaño del texto.
const zoomButton = document.getElementById('zoom');
if (zoomButton) zoomButton.addEventListener('click', () => {
  const enlarged = document.documentElement.classList.toggle('large-text');
  document.documentElement.style.fontSize = enlarged ? '20px' : '';
  zoomButton.setAttribute('aria-pressed', String(enlarged));
  zoomButton.textContent = enlarged ? 'Restablecer texto' : 'Agrandar texto';
});
