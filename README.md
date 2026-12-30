# Smart Job Scam Checker
## AI-Powered Recruitment Fraud Risk Analyzer

A Flask application for reviewing recruitment ads before replying. A student might receive an offer over chat promising immediate selection in exchange for a deposit. This project shows which phrases raised concern, how much each contributed and what to check independently. It cannot determine whether the employer is genuine.

![Desktop homepage](docs/home.png)

## Start here

See [RUN_PROJECT.md](RUN_PROJECT.md) for Windows installation, troubleshooting and restart instructions. From the extracted project folder with Python 3.12 installed, run these commands in PowerShell.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python app.py
```

Visit http://127.0.0.1:5000/. No key is necessary for the rules, history, text PDFs or reports. SQLite initializes automatically. Run `python -m pytest -q` to verify the installation.

## Architecture

```mermaid
flowchart TD
  A[Text] --> D[Editable form]
  B[PDF and pdfplumber] --> D
  C[Image and Tesseract] --> D
  D --> E[Flask input validation]
  E --> F[Regex rules and score]
  F --> G[Optional Gemini explanation]
  F --> H[SQLite session history]
  G --> H
  H --> I[Results dashboard]
  H --> J[ReportLab PDF]
```

The interface uses HTML, local Bootstrap 5 CSS, custom CSS and vanilla JavaScript. Python 3.11+ code uses Flask-WTF, Pillow, pytesseract, pdfplumber, tldextract, google-genai, python-dotenv, sqlite3 and ReportLab. Tests use pytest. Gunicorn serves the Linux demo. No model training or labeled dataset is involved.

## Try these fictional examples

| File in sample_data | Score | What to inspect |
|---|---:|---|
| suspicious_job.txt | 100 | Fee and OTP warnings, capped score |
| ambiguous_job.txt | 35 | Domain difference, urgency, chat restriction |
| legitimate_job.txt | 0 | No-fee wording and company domain |
| gmail_job.txt | 15 | Free email and omitted website |
| no_fee_job.txt | 0 | Negation |
| experienced_job.txt | 0 | High pay with experience |

These are regression examples. Scores measure hand-selected indicators and cannot be interpreted as fraud probabilities. See [project explanation](PROJECT_EXPLANATION.md) for all weights.

## Configuration

- Set SECRET_KEY in .env to a private random string. A temporary local value is generated if omitted. Keep it stable across workers.
- Install [Tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html) with English data for images. Set TESSERACT_CMD if it is outside PATH. Scanned PDFs must be submitted as page images.
- To add [Gemini structured output](https://ai.google.dev/gemini-api/docs/structured-output), set GEMINI_API_KEY and GEMINI_MODEL, restart and opt in per check. Free access depends on the project and model. Request and token limits vary. Review [active quotas](https://ai.google.dev/gemini-api/docs/rate-limits) and [pricing](https://ai.google.dev/gemini-api/docs/pricing). Never assume unlimited or free use.
- Keep inputs to 12,000 characters, 5 MiB per file, 12 PDF pages or 12 megapixels per image. The full multipart request ceiling is 6 MiB.

## Privacy, security and limits

Use fictional or redacted ads. SQLite stores the full reviewed text, results and optional AI response in plaintext on the server. The signed cookie holds a random owner identifier. Browser sessions are separate, but a shared browser profile shares access. Clear history before leaving. Expired sessions can leave rows behind. The operator can access the database. For a complete local reset stop Flask and remove instance/history.db only if all history can be discarded.

Uploads are read from request streams and never saved by filename. Flask handles temporary request storage. Tesseract uses temporary files. Size, extension, image decoding and PDF parsing checks reduce exposure but cannot guarantee harmless files. Do not run a public untrusted document service without sandboxing parsers, memory and CPU limits, retention controls and abuse monitoring.

Forms use CSRF tokens. SQL values are bound parameters. Templates escape data, and a restrictive content policy blocks third-party scripts. Domain matching uses an offline suffix snapshot. No ad links are fetched. Gemini gets only partially masked text and finding names with consent. Names, short numbers or secrets may remain. Its JSON is validated but the advice may still be misleading. Follow independent verification steps.

The English rules may miss new wording, punctuation, agency relationships, complex negation or mixed-language ads. The first website is used unless a labeled website is found. Domain matches can be misleading. OCR can misread numbers. Reports use Western fonts and convert ₹ to INR. Unsupported characters may appear as question marks. Future work includes multilingual fonts and OCR, labeled evaluation, user accounts with expiration and isolated document workers.

## Optional GitHub and Render demo

1. Create an empty GitHub repository. In the project folder run the commands below. Inspect the staged list before committing. Replace the URL with your own.
2. Connect GitHub to Render and select the repository through New → Blueprint using render.yaml. Review the plan and cost before provisioning. For manual setup choose a Python web service, build with `python -m pip install -r requirements.txt` and start with `gunicorn --no-control-socket --bind 0.0.0.0:$PORT --workers 1 --threads 2 --timeout 60 app:app`.
3. Use Python 3.12, set a strong SECRET_KEY, HTTPS_ONLY=1 and optionally the two Gemini settings in Render. Debug stays off. Check build logs, worker logs and /health after deployment. See [Render Flask guide](https://render.com/docs/deploy-flask).
4. This native runtime does not install Tesseract. For hosted OCR use an environment supporting system packages, such as a Debian Docker image with `apt-get update && apt-get install -y tesseract-ocr tesseract-ocr-eng`. Otherwise use paste or PDF.
5. SQLite on ephemeral storage may disappear after restarts or deployments. Keep one service instance. For durable use mount persistent storage for instance/ or migrate to PostgreSQL. The process-wide limit of 30 analysis, extraction and report requests combined per minute is shared by all visitors. Add per-user and upstream limits before public use. Hosting allowances and costs may change.

```powershell
git init
git add .
git status
git commit -m "Build recruitment risk checker with explainable scoring"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/Smart-Job-Scam-Checker.git
git push -u origin main
```

## Packaged files

See PROJECT_STATUS.md for the verified test results. The folder inventory follows.

~~~text
Smart-Job-Scam-Checker/
    .env.example
    .gitignore
    LICENSE
    PROJECT_EXPLANATION.md
    PROJECT_STATUS.md
    README.md
    RUN_PROJECT.md
    app.py
    config.py
    database.py
    docs/home.png
    gemini.py
    ocr.py
    pdf_reader.py
    render.yaml
    report_generator.py
    requirements.txt
    rules.py
    sample_data/ambiguous_job.txt
    sample_data/experienced_job.txt
    sample_data/gmail_job.txt
    sample_data/legitimate_job.txt
    sample_data/no_fee_job.txt
    sample_data/suspicious_job.txt
    scorer.py
    static/css/BOOTSTRAP-LICENSE.txt
    static/css/bootstrap.min.css
    static/css/style.css
    static/icons.svg
    static/js/script.js
    templates/about.html
    templates/base.html
    templates/error.html
    templates/history.html
    templates/index.html
    templates/result.html
    tests/__init__.py
    tests/test_app.py
    tests/test_database.py
    tests/test_extract.py
    tests/test_gemini.py
    tests/test_rules.py
    tests/test_scorer.py
    utils.py
    instance/
    uploads/
~~~
