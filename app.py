# © 2025 Aravindkumar. All Rights Reserved.
# This project, its source code, and all generated files are owned exclusively by Aravindkumar.
# Unauthorized copying, modification, distribution, or use is strictly prohibited.

import os
import re
import tempfile
from collections import Counter
from datetime import datetime
from flask import (Flask, request, render_template, jsonify, send_from_directory,
                   redirect, url_for, session, flash)
import pdfplumber

# Optional OCR imports
OCR_ENABLED = False
try:
    from pdf2image import convert_from_path
    import pytesseract
    OCR_ENABLED = True
except Exception as e:
    # OCR will be disabled if imports fail
    print("OCR dependencies not available:", e)
    OCR_ENABLED = False

# PDF generation
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas as rcanvas
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 12 * 1024 * 1024  # 12 MB
app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'uploads')
app.config['REPORT_FOLDER'] = os.path.join(os.getcwd(), 'reports')
app.secret_key = os.environ.get('FLASK_SECRET', 'dev-secret-key-123')

# Admin credentials (change via env vars for production)
ADMIN_USER = os.environ.get('ADMIN_USER', 'admin')
ADMIN_PASS = os.environ.get('ADMIN_PASS', 'password')

for d in (app.config['UPLOAD_FOLDER'], app.config['REPORT_FOLDER']):
    os.makedirs(d, exist_ok=True)

COMMON_SKILLS = [
    "python","java","javascript","react","node","sql","mysql","postgresql","aws","azure",
    "docker","kubernetes","tensorflow","pytorch","scikit-learn","nlp","computer vision",
    "opencv","pandas","numpy","excel","html","css","rest","graphql","fastapi","flask",
    "django","ml","ai","deep learning","git","bash","linux","spark","hadoop"
]
EDUCATION_TERMS = [
    "bachelor", "b.sc", "bsc", "b.e", "be", "btech", "b.tech",
    "master", "m.sc", "msc", "m.tech", "mtech", "mba", "phd", "doctor"
]

EMAIL_RE = re.compile(r'[\w\.-]+@[\w\.-]+\.\w+')
PHONE_RE = re.compile(r'(\+?\d{1,3}[\s-]?)?(\(?\d{2,4}\)?[\s-]?)?\d{6,12}')

def extract_text_from_pdf(path):
    # Try text-layer extraction first
    text_chunks = []
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                txt = page.extract_text()
                if txt:
                    text_chunks.append(txt)
    except Exception as e:
        print("pdfplumber error:", e)

    text = "\n".join(text_chunks).strip()
    if text:
        return text

    # If PDF has no text layer, try OCR (if enabled)
    if OCR_ENABLED:
        try:
            images = convert_from_path(path, dpi=200)
            ocr_text = []
            for img in images:
                ocr_text.append(pytesseract.image_to_string(img))
            full = "\n".join(ocr_text).strip()
            return full
        except Exception as e:
            print("OCR failed:", e)

    return ""

def extract_contacts(text):
    emails = EMAIL_RE.findall(text)
    phones = PHONE_RE.findall(text)
    phones_clean = []
    for match in phones:
        combined = "".join(match)
        combined = re.sub(r'\D', '', combined)
        if 7 <= len(combined) <= 15:
            phones_clean.append(combined)
    return list(dict.fromkeys(emails)), list(dict.fromkeys(phones_clean))

def extract_top_skills(text, top_n=10):
    txt = text.lower()
    found = []
    for s in COMMON_SKILLS:
        if s.lower() in txt:
            found.append(s)
    words = re.findall(r'\b[a-zA-Z\-]{3,}\b', txt)
    freq = Counter(words)
    common_candidates = [w for w, _ in freq.most_common(50) if w not in COMMON_SKILLS]
    combined = list(dict.fromkeys(found + common_candidates))
    return combined[:top_n]

def extract_experience_years(text):
    years = 0
    matches = re.findall(r'(\d{1,2})\s*\+?\s*years?', text.lower())
    nums = [int(m) for m in matches if 0 < int(m) < 60]
    if nums:
        years = max(nums)
        return years

    ranges = re.findall(r'(\b19|20)\d{2}\b', text)
    if ranges and len(ranges) >= 2:
        try:
            years = abs(int(ranges[-1]) - int(ranges[0]))
            if years > 0 and years < 60:
                return years
        except Exception:
            pass

    near = re.findall(r'(\d{1,2})\s*years?\s*of\s*experience', text.lower())
    if near:
        nums = [int(n) for n in near if 0 < int(n) < 60]
        if nums:
            return max(nums)

    return years

def find_education(text):
    lower = text.lower()
    for term in EDUCATION_TERMS:
        if term in lower:
            return True, term
    return False, None

def compute_score(resume_text, job_description):
    resume_lower = resume_text.lower()
    job_lower = job_description.lower()
    job_words = re.findall(r'\b[a-zA-Z\-]{3,}\b', job_lower)
    job_keywords = [w for w in job_words if len(w) > 2]
    job_keyword_set = set(job_keywords)
    matched_keywords = [w for w in job_keyword_set if w in resume_lower]
    keyword_match_ratio = (len(matched_keywords) / (len(job_keyword_set) or 1))

    top_skills = extract_top_skills(resume_text, top_n=50)
    job_skills = [s for s in COMMON_SKILLS if s in job_lower]
    matched_skills = [s for s in job_skills if s in resume_lower]
    skill_match_ratio = (len(matched_skills) / (len(job_skills) or 1))

    has_edu, edu_term = find_education(resume_text)
    years = extract_experience_years(resume_text)

    score_keywords = int(keyword_match_ratio * 50)
    score_skills = int(skill_match_ratio * 30)
    score_edu = 10 if has_edu else 0
    score_exp = min(10, int((years / 5) * 10)) if years > 0 else 0

    total = score_keywords + score_skills + score_edu + score_exp
    total = max(0, min(100, total))

    return {
        "score": total,
        "breakdown": {
            "keywords": score_keywords,
            "skills": score_skills,
            "education": score_edu,
            "experience": score_exp
        },
        "matched_keywords": matched_keywords,
        "matched_skills": matched_skills,
        "top_skills": top_skills,
        "years_experience": years,
        "education_term": edu_term
    }

# PDF report generator
def generate_pdf_report(result: dict, out_path: str):
    c = rcanvas.Canvas(out_path, pagesize=A4)
    width, height = A4
    left = 50
    y = height - 60

    c.setFont('Helvetica-Bold', 16)
    c.drawString(left, y, 'Resume Analyzer Report')
    c.setFont('Helvetica', 10)
    y -= 24
    c.drawString(left, y, f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}")

    y -= 30
    c.setFont('Helvetica-Bold', 12)
    c.drawString(left, y, f"ATS Score: {result.get('score', 'N/A')} / 100")

    y -= 20
    c.setFont('Helvetica', 10)
    br = result.get('breakdown', {})
    c.drawString(left, y, f"Keywords: {br.get('keywords',0)}  Skills: {br.get('skills',0)}  Education: {br.get('education',0)}  Experience: {br.get('experience',0)}")

    y -= 24
    c.setFont('Helvetica-Bold', 11)
    c.drawString(left, y, 'Contacts:')
    y -= 16
    c.setFont('Helvetica', 10)
    emails = result.get('emails', [])
    phones = result.get('phones', [])
    c.drawString(left, y, 'Emails: ' + (', '.join(emails) if emails else 'None'))
    y -= 14
    c.drawString(left, y, 'Phones: ' + (', '.join(phones) if phones else 'None'))

    y -= 20
    c.setFont('Helvetica-Bold', 11)
    c.drawString(left, y, 'Top Matches:')
    y -= 16
    c.setFont('Helvetica', 10)
    matched_keywords = result.get('matched_keywords', [])
    matched_skills = result.get('matched_skills', [])
    c.drawString(left, y, 'Matched Keywords:')
    y -= 12
    for kw in matched_keywords[:200]:
        c.drawString(left + 10, y, f"- {kw}")
        y -= 12
        if y < 80:
            c.showPage()
            y = height - 60

    y -= 8
    c.setFont('Helvetica-Bold', 11)
    c.drawString(left, y, 'Matched Skills:')
    y -= 16
    c.setFont('Helvetica', 10)
    c.drawString(left, y, ', '.join(matched_skills) if matched_skills else 'None')

    y -= 28
    c.setFont('Helvetica-Bold', 11)
    c.drawString(left, y, 'Suggestions:')
    y -= 16
    c.setFont('Helvetica', 10)
    for s in result.get('suggestions', []):
        c.drawString(left + 6, y, f"- {s}")
        y -= 12
        if y < 80:
            c.showPage()
            y = height - 60

    c.save()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        return jsonify({"error": "No resume uploaded"}), 400

    resume = request.files['resume']
    job_description = request.form.get('job_description', '')
    if resume.filename == '':
        return jsonify({"error": "Empty filename"}), 400

    now = datetime.utcnow().strftime('%Y%m%d%H%M%S')
    basefn = f"resume_{now}_{secure_filename(resume.filename)}"
    tmp_path = os.path.join(app.config['UPLOAD_FOLDER'], basefn)
    resume.save(tmp_path)

    try:
        text = extract_text_from_pdf(tmp_path)
        if not text:
            return jsonify({"error": "Could not extract text. If your PDF is scanned, ensure Tesseract + Poppler are installed and available in PATH."}), 400

        emails, phones = extract_contacts(text)
        analysis = compute_score(text, job_description)
        suggestions = generate_suggestions(analysis, job_description)

        result = {
            "emails": emails,
            "phones": phones,
            "score": analysis['score'],
            "breakdown": analysis['breakdown'],
            "matched_keywords": analysis['matched_keywords'],
            "matched_skills": analysis['matched_skills'],
            "top_skills": analysis['top_skills'],
            "years_experience": analysis['years_experience'],
            "education_term": analysis['education_term'],
            "suggestions": suggestions
        }

        report_id = f"report_{now}.pdf"
        report_path = os.path.join(app.config['REPORT_FOLDER'], report_id)
        generate_pdf_report(result, report_path)

        download_url = url_for('download_report', filename=report_id)

        response = result.copy()
        response['download_url'] = download_url
        return jsonify(response)

    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass

@app.route('/reports/<path:filename>')
def download_report(filename):
    return send_from_directory(app.config['REPORT_FOLDER'], filename, as_attachment=True)

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        user = request.form.get('username')
        pwd = request.form.get('password')
        if user == ADMIN_USER and pwd == ADMIN_PASS:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials', 'error')
            return render_template('admin_login.html')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    items = []
    for fn in sorted(os.listdir(app.config['REPORT_FOLDER']), reverse=True):
        if fn.lower().endswith('.pdf'):
            path = os.path.join(app.config['REPORT_FOLDER'], fn)
            stat = os.stat(path)
            items.append({
                'filename': fn,
                'size_kb': int(stat.st_size / 1024),
                'modified': datetime.utcfromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M UTC'),
                'url': url_for('download_report', filename=fn)
            })

    return render_template('admin_dashboard.html', reports=items)

@app.route('/admin/delete/<filename>', methods=['POST'])
def admin_delete(filename):
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))
    safe = secure_filename(filename)
    p = os.path.join(app.config['REPORT_FOLDER'], safe)
    try:
        os.unlink(p)
        flash('Report deleted', 'success')
    except Exception as e:
        flash('Could not delete: ' + str(e), 'error')
    return redirect(url_for('admin_dashboard'))

def generate_suggestions(analysis, job_description):
    suggestions = []
    if analysis['score'] < 60:
        suggestions.append("Improve matching keywords from the job description: include specific technologies & keywords used in the JD.")
    if not analysis['matched_skills']:
        suggestions.append("Add explicit skill keywords (e.g., 'Python', 'Docker', 'AWS') in skills section.")
    if analysis['years_experience'] == 0:
        suggestions.append("Add clear experience summaries like 'X years of experience in ...' or list date ranges for jobs.")
    if not analysis['education_term']:
        suggestions.append("Mention education (degree names) if relevant to the role.")
    if analysis['score'] >= 80:
        suggestions.append("Strong match — consider customizing the resume objective for the role to further increase ATS ranking.")
    return suggestions

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=True, host='0.0.0.0', port=port)
