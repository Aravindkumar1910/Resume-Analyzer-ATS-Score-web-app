# Resume-Analyzer-ATS-Score-web-app
# 📄 Resume Analyzer + ATS Score Web App  
### Powered by AI • OCR • Flask • PDF Report Generator  
© 2025 Aravindkumar. All Rights Reserved.

---

## 🔥 Overview

This project is a full-stack **AI-powered Resume Analyzer** that evaluates resumes against a job description and generates:

- ✔ ATS (Applicant Tracking System) Score  
- ✔ Keyword Matches  
- ✔ Skill Matches  
- ✔ Experience Estimation  
- ✔ Education Detection  
- ✔ AI-Based Suggestions  
- ✔ **Automatically generated PDF Report**  

It includes **Admin Dashboard** to manage all generated reports.

Supports **scanned PDFs** using **Tesseract OCR** + **Poppler**.

---

## 🚀 Features

### 🔍 Resume Analysis  
- Extracts text using PDFPlumber or OCR  
- Detects:
  - Emails  
  - Phone numbers  
  - Skills  
  - Keywords  
  - Experience  
  - Education  

### 🧠 ATS Score  
- Keyword weightage  
- Skill relevance score  
- Experience score  
- Education score  
- Normalized to **0–100**

### 📝 PDF Report (Auto Generated)  
Each analysis creates a downloadable PDF including:  
- Score breakdown  
- Matches  
- Suggestions  
- Contact details  
- Copyright header  
- Timestamp  

### 🔐 Admin Dashboard  
- View all generated reports  
- Download reports  
- Delete reports  
- Secure login  
- Footer copyright display  

---

## 🧰 Tech Stack

| Component | Technology |
|----------|------------|
| Backend  | Flask (Python) |
| Frontend | HTML, CSS, JavaScript |
| OCR | Tesseract + pdf2image |
| PDF Generation | ReportLab |
| PDF Text Extraction | pdfplumber |
| Storage | Local filesystem |
| Authentication | Session-based |

---

## 📦 Installation Guide

### 1️⃣ Clone the Repository
```bash
git clone <your-repo-url>
cd resume-analyzer
### 2️⃣ Install Dependencies
```bash
pip install -r requirements.txt
### 3️⃣ Run the Application
```bash
python app.py
