(() => {
  const toast = document.querySelector('.toast');
  let toastTimer;

  async function copyText(text) {
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      const area = document.createElement('textarea');
      area.value = text;
      area.style.position = 'fixed';
      area.style.opacity = '0';
      document.body.appendChild(area);
      area.select();
      document.execCommand('copy');
      area.remove();
    }
    toast.textContent = 'Install command copied';
    toast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toast.classList.remove('show'), 1800);
  }

  document.querySelectorAll('.copy-command').forEach((button) => {
    button.addEventListener('click', () => copyText(button.dataset.copy));
  });

  document.querySelector('.copy-terminal')?.addEventListener('click', (event) => {
    copyText(event.currentTarget.dataset.copy);
  });
})();
