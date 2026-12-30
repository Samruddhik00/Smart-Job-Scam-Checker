const ad = document.querySelector('#ad');
if (ad) {
  const file = document.querySelector('#file');
  const feedback = document.querySelector('#feedback');
  const update = () => document.querySelector('#count').value = ad.value.length.toLocaleString('en-US');
  ad.addEventListener('input', update);
  update();
  document.querySelectorAll('[data-tab]').forEach(tab => tab.onclick = () => {
    const mode = tab.dataset.tab;
    document.querySelectorAll('[data-tab]').forEach(t => t.setAttribute('aria-pressed', String(t === tab)));
    document.querySelector('#analysis').hidden = mode !== 'text';
    document.querySelector('#upload').hidden = mode === 'text';
    file.value = '';
    feedback.textContent = '';
    file.accept = mode === 'pdf' ? '.pdf' : '.jpg,.jpeg,.png';
    document.querySelector('#filelabel').textContent = mode === 'pdf' ? 'Select a PDF · 12 pages, 5 MB max' : 'Select PNG or JPEG · 12 MP, 5 MB max';
  });
  file.onchange = () => feedback.textContent = file.files[0]?.name || '';
  function populate(value) {
    if (document.querySelector('[name=kind]').value !== 'Text') {
      document.querySelector('[name=kind]').value = 'Text'; document.querySelector('[for=ad]').textContent = 'Job description';
    }
    document.querySelector('[data-tab=text]').click();
    ad.value = value;
    ad.focus();
    update();
  }
  document.querySelector('#clear').onclick = () => populate('');
  document.querySelectorAll('[data-sample]').forEach(button => button.onclick = () => populate(button.dataset.sample));
}
document.querySelectorAll('form').forEach(form => {
  form.addEventListener('submit', event => {
    if (form.dataset.confirm) {
      if (!confirm(form.dataset.confirm)) return event.preventDefault();
      if (form.action.endsWith('/clear')) {
        const input = document.createElement('input');
        input.type = 'hidden';
        input.name = 'confirm';
        input.value = 'yes';
        form.append(input);
      }
    }
    if (form.dataset.wait) {
      const submit = form.querySelector('button:not([type=button])');
      if (submit.disabled) return event.preventDefault();
      submit.disabled = true;
      submit.innerHTML = '<span class="spinner-border spinner-border-sm"></span> ';
      submit.append(form.dataset.wait + '…');
    }
  });
});
window.addEventListener('pageshow', () => {
  document.querySelectorAll('[data-wait] button:disabled').forEach(b => {
    b.disabled = false;
    b.textContent = b.form.id === 'analysis' ? 'Analyze Job' : 'Extract text';
  });
});
