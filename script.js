/* © 2025 Aravindkumar. All Rights Reserved.
   This project, its source code, and all generated files are owned exclusively by Aravindkumar.
   Unauthorized copying, modification, distribution, or use is strictly prohibited. */

document.getElementById('analyzeBtn').addEventListener('click', async () => {
  const jobDesc = document.getElementById('job_desc').value.trim();
  const resumeInput = document.getElementById('resume');

  hideError();
  if (!jobDesc) {
    showError("Please paste the Job Description before analyzing.");
    return;
  }
  if (!resumeInput.files.length) {
    showError("Please upload a resume PDF.");
    return;
  }

  const file = resumeInput.files[0];
  const form = new FormData();
  form.append('resume', file);
  form.append('job_description', jobDesc);

  showLoading(true);

  try {
    const res = await fetch('/analyze', { method: 'POST', body: form });
    const data = await res.json();
    showLoading(false);
    if (!res.ok) {
      showError(data.error || "Analysis failed.");
      return;
    }
    renderResult(data);
  } catch (err) {
    showLoading(false);
    showError("Network or server error: " + err.message);
  }
});

function renderResult(data) {
  document.getElementById('result').classList.remove('hidden');
  document.getElementById('scoreVal').innerText = data.score;
  const br = data.breakdown;
  document.getElementById('breakdown').innerText =
    `Keywords: ${br.keywords} | Skills: ${br.skills} | Education: ${br.education} | Experience: ${br.experience}`;

  document.getElementById('emails').innerHTML = `<strong>Emails:</strong> ${data.emails.length? data.emails.join(', '): 'None found'}`;
  document.getElementById('phones').innerHTML = `<strong>Phones:</strong> ${data.phones.length? data.phones.join(', '): 'None found'}`;

  document.getElementById('matchedKeywords').innerHTML = `<strong>Matched Keywords:</strong> ${data.matched_keywords.length? data.matched_keywords.join(', '): 'None'}`;
  document.getElementById('matchedSkills').innerHTML = `<strong>Matched Skills:</strong> ${data.matched_skills.length? data.matched_skills.join(', '): 'None'}`;
  document.getElementById('topSkills').innerHTML = `<strong>Top Skills (extracted):</strong> ${data.top_skills.length? data.top_skills.join(', '): 'None'}`;
  document.getElementById('yearsExp').innerHTML = `<strong>Estimated Years Experience:</strong> ${data.years_experience? data.years_experience : 'Unknown'}`;
  document.getElementById('education').innerHTML = `<strong>Education Term Found:</strong> ${data.education_term? data.education_term: 'Not detected'}`;

  const sugList = document.getElementById('suggestions');
  sugList.innerHTML = '';
  if (data.suggestions && data.suggestions.length) {
    data.suggestions.forEach(s => {
      const li = document.createElement('li');
      li.innerText = s;
      sugList.appendChild(li);
    });
  } else {
    const li = document.createElement('li');
    li.innerText = 'No suggestions — strong match!';
    sugList.appendChild(li);
  }

  // Add download link (remove previous if exists)
  const existing = document.getElementById('downloadReportLink');
  if (existing) existing.remove();
  if (data.download_url) {
    const link = document.createElement('a');
    link.href = data.download_url;
    link.id = 'downloadReportLink';
    link.innerText = 'Download PDF Report';
    link.download = '';
    link.style.display = 'inline-block';
    link.style.marginTop = '10px';
    document.getElementById('result').appendChild(link);
  }

  window.scrollTo({ top: 0, behavior: 'smooth' });
}

function showError(msg) {
  const el = document.getElementById('error');
  el.innerText = msg;
  el.classList.remove('hidden');
}
function hideError() {
  const el = document.getElementById('error');
  el.classList.add('hidden');
  el.innerText = '';
}
function showLoading(state) {
  const btn = document.getElementById('analyzeBtn');
  if (state) {
    btn.disabled = true; btn.innerText = 'Analyzing...';
  } else {
    btn.disabled = false; btn.innerText = 'Analyze Resume';
  }
}
