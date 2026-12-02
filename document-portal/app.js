const pdfPath = '/api/document';
const form = document.querySelector('#securityForm');
const codeInput = document.querySelector('#securityCode');
const error = document.querySelector('#codeError');
const accessScreen = document.querySelector('#accessScreen');
const viewerScreen = document.querySelector('#viewerScreen');
const pdfViewer = document.querySelector('#pdfViewer');
const mobilePdfViewer = document.querySelector('#mobilePdfViewer');
let mobileDocumentLoaded = false;

document.querySelector('#year').textContent = new Date().getFullYear();

document.querySelector('#toggleCode').addEventListener('click', (event) => {
  const isHidden = codeInput.type === 'password';
  codeInput.type = isHidden ? 'text' : 'password';
  event.currentTarget.textContent = isHidden ? 'Hide' : 'Show';
  event.currentTarget.setAttribute('aria-label', `${isHidden ? 'Hide' : 'Show'} security code`);
});

function showViewer() {
  accessScreen.hidden = true;
  viewerScreen.hidden = false;
  if (window.matchMedia('(max-width: 650px)').matches) {
    loadMobilePdf();
  } else {
    pdfViewer.src = pdfPath;
  }
  window.scrollTo(0, 0);
}

function exitViewer() {
  pdfViewer.src = '';
  mobilePdfViewer.replaceChildren();
  mobileDocumentLoaded = false;
  viewerScreen.hidden = true;
  accessScreen.hidden = false;
  codeInput.value = '';
  codeInput.focus();
  fetch('/api/logout', { method: 'POST' }).catch(() => {});
}

async function loadMobilePdf() {
  if (mobileDocumentLoaded) return;
  mobileDocumentLoaded = true;
  mobilePdfViewer.innerHTML = '<div class="pdf-loading">Loading secure document…</div>';

  if (!window.pdfjsLib) {
    mobilePdfViewer.innerHTML = '<div class="pdf-error">The document viewer could not load. Please use the Download button to open the PDF.</div>';
    return;
  }

  try {
    window.pdfjsLib.GlobalWorkerOptions.workerSrc = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/pdf.worker.min.js';
    const pdf = await window.pdfjsLib.getDocument({ url: pdfPath, withCredentials: true }).promise;
    mobilePdfViewer.replaceChildren();
    const observer = new IntersectionObserver((entries) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting || entry.target.dataset.rendered) return;
        entry.target.dataset.rendered = 'true';
        renderPdfPage(pdf, Number(entry.target.dataset.page), entry.target);
        observer.unobserve(entry.target);
      });
    }, { root: document.querySelector('.pdf-frame-wrap'), rootMargin: '700px 0px' });

    for (let pageNumber = 1; pageNumber <= pdf.numPages; pageNumber += 1) {
      const page = document.createElement('div');
      page.className = 'pdf-page';
      page.dataset.page = pageNumber;
      page.setAttribute('aria-label', `Page ${pageNumber} of ${pdf.numPages}`);
      mobilePdfViewer.append(page);
      observer.observe(page);
    }
  } catch (error) {
    mobilePdfViewer.innerHTML = '<div class="pdf-error">We could not display this document. Use the Download button to open it in your PDF app.</div>';
    console.error(error);
  }
}

async function renderPdfPage(pdf, pageNumber, container) {
  try {
    const page = await pdf.getPage(pageNumber);
    const baseViewport = page.getViewport({ scale: 1 });
    const availableWidth = Math.max(container.clientWidth, 280);
    const viewport = page.getViewport({ scale: availableWidth / baseViewport.width });
    const canvas = document.createElement('canvas');
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.floor(viewport.width * ratio);
    canvas.height = Math.floor(viewport.height * ratio);
    const context = canvas.getContext('2d');
    context.scale(ratio, ratio);
    container.append(canvas);
    await page.render({ canvasContext: context, viewport }).promise;
  } catch (error) {
    container.textContent = `Page ${pageNumber} could not be rendered.`;
  }
}

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  const submitButton = form.querySelector('button[type="submit"]');
  submitButton.disabled = true;
  submitButton.textContent = 'Verifying…';
  try {
    const response = await fetch('/api/access', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ code: codeInput.value })
    });
    if (!response.ok) throw new Error('Invalid code');
    error.textContent = '';
    error.classList.remove('visible');
    codeInput.classList.remove('invalid');
    showViewer();
  } catch {
    error.textContent = 'That security code is incorrect. Please try again.';
    error.classList.add('visible');
    codeInput.classList.add('invalid');
    codeInput.focus();
  } finally {
    submitButton.disabled = false;
    submitButton.innerHTML = 'View document <span aria-hidden="true">→</span>';
  }
});

codeInput.addEventListener('input', () => {
  error.classList.remove('visible');
  codeInput.classList.remove('invalid');
});

document.querySelector('#exitButton').addEventListener('click', exitViewer);
document.querySelector('#exitLink').addEventListener('click', (event) => { event.preventDefault(); exitViewer(); });
