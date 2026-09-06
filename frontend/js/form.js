// Default data as fallback
const DEFAULT_BRANCHES_BY_STREAM = {
  PCM: ['Computer Science & Engineering (CSE)', 'CSE - AI & ML', 'CSE - Data Science', 'CSE - Cybersecurity', 'Electronics & Communication (ECE)', 'Electrical Engineering (EE)', 'Mechanical Engineering', 'Civil Engineering', 'Chemical Engineering', 'Aerospace Engineering', 'Information Technology (IT)'],
  PCB: ['MBBS', 'BDS (Dentistry)', 'B.Pharm', 'B.Sc Nursing', 'BPT (Physiotherapy)', 'Biotechnology Engineering'],
  PCMB: ['Computer Science & Engineering (CSE)', 'CSE - AI & ML', 'MBBS', 'BDS (Dentistry)', 'B.Pharm', 'B.Sc Nursing', 'Electronics & Communication (ECE)', 'Mechanical Engineering', 'Biotechnology Engineering'],
  Commerce: ['BBA', 'BBA Finance', 'BBA Marketing', 'BBA HR', 'B.Com', 'B.Com (Hons)', 'Economics (Hons)', 'LLB (Law - 5 year integrated)', 'BJMC (Journalism & Mass Communication)'],
  'Arts/Humanities': ['BA (Economics, Psychology, Sociology)', 'LLB (Law - 5 year integrated)', 'BJMC (Journalism & Mass Communication)', 'B.Des (Design)', 'BBA', 'B.Com']
};

const DEFAULT_EXAMS_BY_STREAM = {
  PCM: ['JEE Main', 'JEE Advanced', 'MHT-CET (Engineering)', 'BITSAT', 'VITEEE', 'SRMJEEE'],
  PCB: ['NEET UG'],
  PCMB: ['JEE Main', 'JEE Advanced', 'NEET UG', 'MHT-CET (Engineering)', 'BITSAT', 'VITEEE'],
  Commerce: ['CUET', 'SET (Symbiosis)', 'IPMAT (IIM Indore/Rohtak)'],
  'Arts/Humanities': ['CUET', 'CLAT', 'SET (Symbiosis)']
};

const DEFAULT_EXAM_INPUT_TYPES = {
  'JEE Main': { type: 'rank', placeholder: 'e.g. 5000' },
  'JEE Advanced': { type: 'rank', placeholder: 'e.g. 500' },
  'NEET UG': { type: 'rank', placeholder: 'e.g. 200' },
  'MHT-CET (Engineering)': { type: 'percentile', placeholder: 'e.g. 98.5' },
  'BITSAT': { type: 'score', placeholder: 'e.g. 360' },
  'VITEEE': { type: 'rank', placeholder: 'e.g. 50000' },
  'SRMJEEE': { type: 'rank', placeholder: 'e.g. 10000' },
  'CUET': { type: 'percentile', placeholder: 'e.g. 95' },
  'SET (Symbiosis)': { type: 'percentile', placeholder: 'e.g. 60' },
  'IPMAT (IIM Indore/Rohtak)': { type: 'percentile', placeholder: 'e.g. 80' },
  'CLAT': { type: 'rank', placeholder: 'e.g. 50' }
};

const DEFAULT_INDIAN_STATES = [
  'Andhra Pradesh','Arunachal Pradesh','Assam','Bihar','Chhattisgarh',
  'Goa','Gujarat','Haryana','Himachal Pradesh','Jharkhand','Karnataka',
  'Kerala','Madhya Pradesh','Maharashtra','Manipur','Meghalaya','Mizoram',
  'Nagaland','Odisha','Punjab','Rajasthan','Sikkim','Tamil Nadu',
  'Telangana','Tripura','Uttar Pradesh','Uttarakhand','West Bengal',
  'Delhi','Jammu & Kashmir','Ladakh','Chandigarh','Puducherry',
  'Andaman & Nicobar Islands','Dadra & Nagar Haveli','Lakshadweep'
];

let BRANCHES_BY_STREAM = DEFAULT_BRANCHES_BY_STREAM;
let EXAMS_BY_STREAM = DEFAULT_EXAMS_BY_STREAM;
let EXAM_INPUT_TYPES = DEFAULT_EXAM_INPUT_TYPES;
let INDIAN_STATES = DEFAULT_INDIAN_STATES;
let constantsLoaded = false;

async function loadConstants() {
  try {
    const res = await fetch(`${API_BASE}/constants`);
    if (res.ok) {
      const data = await res.json();
      BRANCHES_BY_STREAM = data.branches_by_stream;
      EXAMS_BY_STREAM = data.exams_by_stream;

      const typesMap = {};
      Object.entries(data.exam_input_types).forEach(([key, val]) => {
        typesMap[key] = {
          type: val,
          placeholder: val === 'rank' ? 'e.g. 5000' :
                       val === 'percentile' ? 'e.g. 95.0' :
                       'e.g. 300'
        };
      });
      EXAM_INPUT_TYPES = typesMap;
      INDIAN_STATES = data.indian_states;
    }
  } catch (_) {
    // Use defaults if backend not reachable
  }
  constantsLoaded = true;
  document.getElementById('formBody')?.style.setProperty('display', 'block');
  document.getElementById('formLoading')?.style.setProperty('display', 'none');
  renderLocations();
}

let selectedStream = '';
let selectedBranches = new Set();
let selectedExams = new Set();
let selectedLocations = new Set();

document.addEventListener('DOMContentLoaded', async () => {
  await loadConstants();
});

document.querySelectorAll('.stream-card').forEach(card => {
  card.addEventListener('click', () => {
    document.querySelectorAll('.stream-card').forEach(c => c.classList.remove('selected'));
    card.classList.add('selected');
    selectedStream = card.dataset.stream;
    document.getElementById('selectedStream').value = selectedStream;
    selectedBranches.clear();
    selectedExams.clear();
    renderBranches();
    renderExams();
    renderRankInputs();
  });
});

function renderBranches() {
  const section = document.getElementById('branchSection');
  const grid = document.getElementById('branchGrid');
  grid.innerHTML = '';
  (BRANCHES_BY_STREAM[selectedStream] || []).forEach(branch => {
    const item = document.createElement('label');
    item.className = 'checkbox-item';
    item.innerHTML = `<input type="checkbox" value="${branch}" /> ${branch}`;
    const cb = item.querySelector('input');
    cb.addEventListener('change', () => {
      if (cb.checked) { selectedBranches.add(branch); item.classList.add('checked'); }
      else { selectedBranches.delete(branch); item.classList.remove('checked'); }
    });
    grid.appendChild(item);
  });
  section.style.display = 'block';
}

function renderExams() {
  const section = document.getElementById('examSection');
  const grid = document.getElementById('examGrid');
  grid.innerHTML = '';
  (EXAMS_BY_STREAM[selectedStream] || []).forEach(exam => {
    const item = document.createElement('label');
    item.className = 'checkbox-item';
    item.innerHTML = `<input type="checkbox" value="${exam}" /> ${exam}`;
    const cb = item.querySelector('input');
    cb.addEventListener('change', () => {
      if (cb.checked) { selectedExams.add(exam); item.classList.add('checked'); }
      else { selectedExams.delete(exam); item.classList.remove('checked'); }
      renderRankInputs();
    });
    grid.appendChild(item);
  });
  section.style.display = 'block';
}

function renderRankInputs() {
  const section = document.getElementById('rankSection');
  const container = document.getElementById('rankInputs');
  container.innerHTML = '';
  if (selectedExams.size === 0) { section.style.display = 'none'; return; }
  selectedExams.forEach(exam => {
    const info = EXAM_INPUT_TYPES[exam] || { type: 'score', placeholder: 'Enter value' };
    const group = document.createElement('div');
    group.className = 'rank-input-group';
    group.innerHTML = `
      <label>${exam}</label>
      <input type="number" id="rank_${exam.replace(/\s+/g,'_')}" placeholder="${info.placeholder}" min="0" step="0.01" />
      <select id="type_${exam.replace(/\s+/g,'_')}">
        <option value="rank" ${info.type==='rank'?'selected':''}>Rank</option>
        <option value="percentile" ${info.type==='percentile'?'selected':''}>Percentile</option>
        <option value="score" ${info.type==='score'?'selected':''}>Score</option>
      </select>`;
    container.appendChild(group);
  });
  section.style.display = 'block';
}

function renderLocations(filter = '') {
  const grid = document.getElementById('locationGrid');
  if (!grid) return;
  grid.innerHTML = '';
  INDIAN_STATES.filter(s => s.toLowerCase().includes(filter.toLowerCase())).forEach(state => {
    const item = document.createElement('label');
    item.className = 'checkbox-item' + (selectedLocations.has(state) ? ' checked' : '');
    item.innerHTML = `<input type="checkbox" value="${state}" ${selectedLocations.has(state)?'checked':''} /> ${state}`;
    const cb = item.querySelector('input');
    cb.addEventListener('change', () => {
      if (cb.checked) { selectedLocations.add(state); item.classList.add('checked'); }
      else { selectedLocations.delete(state); item.classList.remove('checked'); }
    });
    grid.appendChild(item);
  });
}

document.getElementById('locationSearch')?.addEventListener('input', e => renderLocations(e.target.value));

document.getElementById('selectAllLocations')?.addEventListener('click', () => {
  const filter = document.getElementById('locationSearch').value;
  INDIAN_STATES.filter(s => s.toLowerCase().includes(filter.toLowerCase())).forEach(s => selectedLocations.add(s));
  renderLocations(filter);
});

document.getElementById('clearAllLocations')?.addEventListener('click', () => {
  const filter = document.getElementById('locationSearch').value;
  selectedLocations.clear();
  renderLocations(filter);
});

document.getElementById('annualBudget')?.addEventListener('input', e => {
  const val = parseInt(e.target.value);
  const display = document.getElementById('budgetDisplay');
  display.textContent = val ? `\u20b9 ${val.toLocaleString('en-IN')} per year` : '';
});

document.getElementById('studentForm')?.addEventListener('submit', (e) => {
  e.preventDefault();
  const errorEl = document.getElementById('formError');
  errorEl.style.display = 'none';

  if (!selectedStream) { showError('Please select your stream.'); return; }
  if (selectedBranches.size === 0) { showError('Please select at least one branch/course.'); return; }
  if (selectedLocations.size === 0) { showError('Please select at least one preferred location.'); return; }

  const examRanks = [];
  selectedExams.forEach(exam => {
    const key = exam.replace(/\s+/g, '_');
    const val = parseFloat(document.getElementById(`rank_${key}`)?.value);
    const type = document.getElementById(`type_${key}`)?.value || 'rank';
    if (val) examRanks.push({ exam_name: exam, rank_or_score: val, input_type: type });
  });

  const profile = {
    hsc_percentage: parseFloat(document.getElementById('hscPercentage').value),
    stream: selectedStream,
    selected_branches: Array.from(selectedBranches),
    exam_ranks: examRanks,
    preferred_locations: Array.from(selectedLocations),
    annual_budget: parseFloat(document.getElementById('annualBudget').value)
  };

  sessionStorage.setItem('collegeAIProfile', JSON.stringify(profile));
  window.location.href = 'results.html';
});

function showError(msg) {
  const el = document.getElementById('formError');
  el.textContent = msg;
  el.style.display = 'block';
  el.scrollIntoView({ behavior: 'smooth', block: 'center' });
}
