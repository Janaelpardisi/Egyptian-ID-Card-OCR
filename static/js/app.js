/* ────────────────────────────────────────────────────────────────────────────
   app.js – Egyptian ID OCR frontend logic
   ──────────────────────────────────────────────────────────────────────────── */

const API_ENDPOINT = '/api/extract';

const fileInput      = document.getElementById('fileInput');
const uploadZone     = document.getElementById('uploadZone');
const previewWrap    = document.getElementById('previewWrap');
const previewImg     = document.getElementById('previewImg');
const previewName    = document.getElementById('previewName');
const previewSize    = document.getElementById('previewSize');
const analyzeBtn     = document.getElementById('analyzeBtn');
const resetBtn       = document.getElementById('resetBtn');
const uploadSection  = document.getElementById('uploadSection');
const loadingSection = document.getElementById('loadingSection');
const resultsSection = document.getElementById('resultsSection');
const errorBox       = document.getElementById('errorBox');
const errorMsg       = document.getElementById('errorMsg');
const stepLabel      = document.getElementById('stepLabel');

let selectedFile = null;

const STEPS = [
  'Detecting ID card boundaries…',
  'Cropping card region…',
  'Running field detection…',
  'Extracting Arabic text via OCR…',
  'Decoding national ID number…',
  'Finalizing results…',
];

/* ── Drag & drop ── */
uploadZone.addEventListener('dragover', e => {
  e.preventDefault();
  uploadZone.classList.add('drag-over');
});

uploadZone.addEventListener('dragleave', () => uploadZone.classList.remove('drag-over'));

uploadZone.addEventListener('drop', e => {
  e.preventDefault();
  uploadZone.classList.remove('drag-over');
  const file = e.dataTransfer.files[0];
  if (file) setFile(file);
});

uploadZone.addEventListener('click', () => fileInput.click());

fileInput.addEventListener('change', () => {
  if (fileInput.files.length) setFile(fileInput.files[0]);
});

/* ── File handling ── */
function setFile(file) {
  selectedFile = file;
  const url = URL.createObjectURL(file);
  previewImg.src = url;
  previewName.textContent = file.name;
  previewSize.textContent = formatSize(file.size);
  previewWrap.style.display = 'block';
  errorBox.classList.remove('show');
  analyzeBtn.disabled = false;
}

function formatSize(bytes) {
  if (bytes < 1024)       return bytes + ' B';
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

/* ── Reset ── */
resetBtn.addEventListener('click', resetUI);
function resetUI() {
  selectedFile     = null;
  fileInput.value  = '';
  previewWrap.style.display = 'none';
  previewImg.src   = '';
  analyzeBtn.disabled = false;
  uploadSection.style.display  = 'block';
  loadingSection.style.display = 'none';
  resultsSection.style.display = 'none';
  errorBox.classList.remove('show');
}

/* ── Analyse ── */
analyzeBtn.addEventListener('click', async () => {
  if (!selectedFile) return;

  // Switch to loading view
  uploadSection.style.display  = 'none';
  loadingSection.style.display = 'flex';
  resultsSection.style.display = 'none';
  errorBox.classList.remove('show');

  // Cycle through step labels while waiting
  let stepIdx = 0;
  stepLabel.textContent = STEPS[0];
  const stepTimer = setInterval(() => {
    stepIdx = (stepIdx + 1) % STEPS.length;
    stepLabel.textContent = STEPS[stepIdx];
  }, 1400);

  try {
    const formData = new FormData();
    formData.append('file', selectedFile);

    const res  = await fetch(API_ENDPOINT, { method: 'POST', body: formData });
    const body = await res.json();

    clearInterval(stepTimer);

    if (!res.ok || !body.success) {
      throw new Error(body.detail || 'Unknown server error.');
    }

    renderResults(body.data);

  } catch (err) {
    clearInterval(stepTimer);
    uploadSection.style.display  = 'block';
    loadingSection.style.display = 'none';
    errorMsg.innerHTML = `<strong>Processing failed</strong>${err.message}`;
    errorBox.classList.add('show');
  }
});

/* ── Render results ── */
function renderResults(d) {
  loadingSection.style.display = 'none';
  resultsSection.style.display = 'block';

  const gender = d.gender || 'Unknown';
  const genderClass = gender.toLowerCase() === 'female' ? 'gender-female' : 'gender-male';
  const genderIcon  = gender.toLowerCase() === 'female' ? '♀' : '♂';

  document.getElementById('resFirstName').textContent  = d.first_name  || '—';
  document.getElementById('resSecondName').textContent = d.second_name || '—';
  document.getElementById('resFullName').textContent   = d.full_name   || '—';
  document.getElementById('resNID').textContent        = formatNID(d.national_id);
  document.getElementById('resAddress').textContent    = d.address     || '—';
  document.getElementById('resBirth').textContent      = d.birth_date  || '—';
  document.getElementById('resGov').textContent        = d.governorate || '—';

  const genderEl = document.getElementById('resGender');
  genderEl.className = `gender-badge ${genderClass}`;
  genderEl.textContent = `${genderIcon} ${gender}`;
}

function formatNID(nid) {
  if (!nid || nid.length !== 14) return nid || '—';
  // Format: X-YYMMDD-GG-XXXXX-C
  return `${nid.slice(0,1)} - ${nid.slice(1,7)} - ${nid.slice(7,9)} - ${nid.slice(9,13)} - ${nid.slice(13)}`;
}
