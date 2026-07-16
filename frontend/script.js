// ---------- Login page logic ----------
const loginForm = document.getElementById('loginForm');
if (loginForm) {
  const errorMsg = document.getElementById('errorMsg');

  loginForm.addEventListener('submit', (e) => {
    e.preventDefault();
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;

    if (!email.includes('@') || password.length < 4) {
      errorMsg.classList.add('visible');
      return;
    }

    errorMsg.classList.remove('visible');

    // Demo-only local session (replace with real auth call to your backend)
    localStorage.setItem('vantage_user_email', email);
    window.location.href = 'home.html';
  });

  const signupLink = document.getElementById('signupLink');
  if (signupLink) {
    signupLink.addEventListener('click', (e) => {
      e.preventDefault();
      alert('Sign-up flow not built yet — this is a login-only demo page for now.');
    });
  }
}

// ---------- Backend connection ----------
// Change this to your deployed backend URL once it's live (e.g. Render URL)
const API_BASE_URL = 'http://localhost:8000';

const resultsSection = document.getElementById('resultsSection');
const resultsLoading = document.getElementById('resultsLoading');
const resultsContent = document.getElementById('resultsContent');
const resultsError = document.getElementById('resultsError');

function renderList(elementId, items) {
  const el = document.getElementById(elementId);
  el.innerHTML = '';
  (items || []).forEach(item => {
    const li = document.createElement('li');
    li.textContent = item;
    el.appendChild(li);
  });
}

function renderStats(statsObj) {
  const grid = document.getElementById('statsGrid');
  grid.innerHTML = '';
  Object.entries(statsObj || {}).forEach(([colName, stats]) => {
    const tile = document.createElement('div');
    tile.className = 'stat-tile';
    tile.innerHTML = `
      <div class="stat-name">${colName}</div>
      <div class="stat-value">avg ${stats.mean}</div>
    `;
    grid.appendChild(tile);
  });
}

async function runAnalysis(file, question) {
  resultsSection.classList.add('visible');
  resultsLoading.classList.add('visible');
  resultsContent.classList.remove('visible');
  resultsError.classList.remove('visible');

  const formData = new FormData();
  formData.append('file', file);
  formData.append('question', question || '');

  try {
    const response = await fetch(`${API_BASE_URL}/analyze`, {
      method: 'POST',
      body: formData
    });

    if (!response.ok) {
      const errBody = await response.json().catch(() => ({}));
      throw new Error(errBody.detail || `Server responded with ${response.status}`);
    }

    const data = await response.json();

    document.getElementById('aiSummary').textContent = data.insights.summary || 'No summary available.';
    renderList('aiPros', data.insights.pros);
    renderList('aiCons', data.insights.cons);
    renderList('aiRecommendations', data.insights.recommendations);
    renderStats(data.analysis.summary_stats);

    resultsLoading.classList.remove('visible');
    resultsContent.classList.add('visible');
  } catch (err) {
    resultsLoading.classList.remove('visible');
    resultsError.classList.add('visible');
    resultsError.textContent = `Couldn't complete analysis: ${err.message}. Is the backend running at ${API_BASE_URL}?`;
  }
}

// ---------- Dashboard page logic ----------
const attachBtn = document.getElementById('attachBtn');
const fileInput = document.getElementById('fileInput');
const fileChip = document.getElementById('fileChip');
const fileName = document.getElementById('fileName');
const removeFile = document.getElementById('removeFile');
const sendBtn = document.getElementById('sendBtn');
const promptInput = document.getElementById('promptInput');
const userBadge = document.getElementById('userBadge');

if (attachBtn && fileInput) {
  attachBtn.addEventListener('click', () => fileInput.click());

  fileInput.addEventListener('change', () => {
    if (fileInput.files.length > 0) {
      fileName.textContent = fileInput.files[0].name;
      fileChip.classList.add('visible');
      attachBtn.style.display = 'none';
    }
  });

  removeFile.addEventListener('click', () => {
    fileInput.value = '';
    fileChip.classList.remove('visible');
    attachBtn.style.display = 'flex';
  });
}

if (sendBtn) {
  sendBtn.addEventListener('click', () => {
    const hasFile = fileInput && fileInput.files.length > 0;
    const questionText = promptInput ? promptInput.value.trim() : '';

    if (!hasFile) {
      promptInput.focus();
      promptInput.placeholder = 'Please attach a data file first (.csv or .xlsx)...';
      return;
    }

    runAnalysis(fileInput.files[0], questionText);
  });
}

if (userBadge) {
  const savedEmail = localStorage.getItem('vantage_user_email');
  if (savedEmail) {
    userBadge.textContent = savedEmail[0].toUpperCase();
  } else {
    // no session — bounce back to login in a real app
  }
}
