async function loadResults() {
  const profileStr = sessionStorage.getItem('collegeAIProfile');
  if (!profileStr) { window.location.href = 'form.html'; return; }

  try {
    const res = await fetch(`${API_BASE}/recommend/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: profileStr
    });
    if (!res.ok) throw new Error(`Server error: ${res.status}`);
    const data = await res.json();
    renderResults(data.colleges || [], JSON.parse(profileStr));
  } catch (err) {
    showError(err.message);
  }
}

function renderResults(colleges, profile) {
  document.getElementById('loadingScreen').style.display = 'none';
  document.getElementById('resultsPage').style.display = 'block';
  document.getElementById('resultsSubtitle').textContent =
    `Found ${colleges.length} matching college${colleges.length !== 1 ? 's' : ''} for your profile (${profile.stream} | ₹${parseInt(profile.annual_budget).toLocaleString('en-IN')}/yr budget)`;

  const list = document.getElementById('collegeList');

  if (colleges.length === 0) {
    list.innerHTML = `<div class="no-results"><div class="icon">🔍</div><h2>No colleges found</h2><p>Try adjusting your budget, locations, or exam scores.</p><a href="form.html" class="btn btn-primary" style="margin-top:16px">← Edit Profile</a></div>`;
    return;
  }

  colleges.forEach((college, index) => {
    const rankClass = index === 0 ? 'gold' : index === 1 ? 'silver' : index === 2 ? 'bronze' : '';
    const matchScore = college.match_score ? Math.round(college.match_score) : null;
    const fees = college.annual_fees ? `₹${parseInt(college.annual_fees).toLocaleString('en-IN')}/yr` : 'N/A';

    const cutoffHtml = college.exam_cutoffs
      ? Object.entries(college.exam_cutoffs).map(([exam, val]) => `<span class="cutoff-tag">${exam}: ${val}</span>`).join('')
      : '';

    const coursesHtml = (college.courses_offered || []).slice(0, 6)
      .map(c => `<span class="course-tag" style="cursor:pointer" onclick="showFees('${c}', '${fees}')" title="Click to see fees">${c} 💰</span>`).join('');


    const insights = college.community_insights;
    const insightsHtml = insights ? `
      <div class="insights-section">
        <h4>💬 Community Insights</h4>
        <div class="insight-grid">
          <div class="insight-item"><h5>🏢 Placements</h5><p>${insights.placements}</p></div>
          <div class="insight-item"><h5>🏠 Hostel Life</h5><p>${insights.hostel_life}</p></div>
          <div class="insight-item"><h5>👨‍🏫 Faculty</h5><p>${insights.faculty_feedback}</p></div>
          <div class="insight-item"><h5>⭐ General</h5><p>${insights.general_reviews}</p></div>
        </div>
      </div>
      ${insights.harsh_truths ? `<div class="harsh-truths"><h4>⚠️ Harsh Truths</h4><p>${insights.harsh_truths}</p></div>` : ''}` : '';

    const card = document.createElement('div');
    card.className = 'college-card';
    card.innerHTML = `
      <div class="college-card-header">
        <div style="display:flex;align-items:center;gap:14px;flex:1">
          <div class="college-rank ${rankClass}">#${index + 1}</div>
          <div class="college-info">
            <div class="college-name">${college.name}</div>
            <div class="college-location">📍 ${college.location}, ${college.state}</div>
          </div>
        </div>
        ${matchScore !== null ? `<div class="match-score"><div class="match-percent">${matchScore}%</div><div class="match-label">Match Score</div></div>` : ''}
      </div>
      <div class="college-meta">
        <span class="meta-badge">💰 ${fees}</span>
        ${college.ranking ? `<span class="meta-badge">🏆 Rank #${college.ranking}</span>` : ''}
        <span class="meta-badge">📍 ${college.state}</span>
      </div>
      ${coursesHtml ? `<div class="college-courses"><h4>Courses Offered</h4><div class="course-tags">${coursesHtml}</div></div>` : ''}
      ${cutoffHtml ? `<div class="college-cutoffs"><h4>Exam Cutoffs</h4><div class="cutoff-tags">${cutoffHtml}</div></div>` : ''}
      ${insightsHtml}
      <div class="college-footer">
        <a href="${college.official_website}" target="_blank" rel="noopener" class="website-link">🌐 Visit Official Website →</a>
      </div>`;
    list.appendChild(card);
  });
}

function showError(msg) {
  document.getElementById('loadingScreen').style.display = 'none';
  document.getElementById('errorScreen').style.display = 'flex';
  document.getElementById('errorMessage').textContent =
    `Make sure the backend is running at ${API_BASE}. Error: ${msg}`;
}

function showFees(course, fees) {
  alert(`💰 Fees for ${course}:\n\n${fees} per year\n\n(This is the annual college fee. Branch-specific fees may vary slightly.)`);
}


loadResults();

// Back to top button visibility
window.addEventListener('scroll', () => {
  const btn = document.getElementById('backToTop');
  if (!btn) return;
  btn.style.display = window.scrollY > 400 ? 'flex' : 'none';
});
