# How to explain the project

Imagine getting a message offering a job without an interview. The sender asks for a deposit before sharing the offer letter. You want to understand which parts deserve caution. The checker highlights those phrases, explains the points and suggests concrete questions to ask.

## Follow one request

1. Flask is the Python web server interface. A route connects a URL and HTTP method to a Python function. GET / renders index.html. Jinja combines the template with sample text and a CSRF token. JavaScript changes tabs, counts characters and disables the submit button during work.
2. For an upload, the browser posts a multipart form to /extract. A PDF has selectable characters that pdfplumber can read page by page. A screenshot contains pixels. Pillow checks the actual image, corrects orientation, converts to grayscale and adjusts contrast. Tesseract recognizes English words. Both paths return an editable textarea so the user can fix errors or redact details. Nothing has been scored yet.
3. POST /check receives reviewed text. The server validates the input even if JavaScript is disabled or changed. The ten rules return structured findings. Each includes an ID, explanation, exact evidence where available, points, severity and action. Missing information gets a descriptive message.
4. The scorer keeps one entry per ID, adds points and caps the result. Gemini can optionally explain what the findings mean. Only the Python scorer sets the displayed risk category.
5. SQLite inserts one row with the reviewed text, source, score, risk level, JSON, timestamp and owner. A 303 redirect opens GET /result/ID. Refreshing this GET reads the saved row without submitting another ad.
6. GET /history searches the current session. POST /history/ID/delete removes a row. POST /history/clear requires confirmation. GET /report/ID builds a PDF in memory. GET /about describes limitations and GET /health checks that the server responds.

## Module guide

| File | Main responsibility |
|---|---|
| app.py | home, extract, check, result, history and download connect HTTP forms with Python functions. record checks ownership. throttle limits expensive requests. |
| config.py | Reads .env, initializes the secret, session settings, database path and limits. |
| utils.py | clean rejects empty or overlong input. extract_file sanitizes the name for extension checks and dispatches bytes. |
| pdf_reader.py | read_pdf validates the header, handles locked or damaged PDFs and rejects pages without readable text. |
| ocr.py | read_image validates PNG or JPEG and invokes Tesseract with a 15-second timeout. |
| rules.py | detect gathers indicator functions. salaries identifies amounts and periods. matches checks nearby negation. contacts compares base domains offline. |
| scorer.py | analyze adds unique findings and collects warnings. category applies the three thresholds. |
| gemini.py | explain masks some identifiers, sends a structured request with a 12-second HTTP timeout and falls back on failure. validate checks keys, types and lengths. |
| database.py | init creates the table and index. connection handles transactions and closes the file. save, get, history, delete and clear use parameterized SQL. |
| report_generator.py | report turns a stored record into paragraphs that wrap across PDF pages. |
| tests/ | test_rules and test_scorer check logic. test_extract covers files. test_database checks queries. test_gemini uses mocks. test_app exercises Flask routes. The empty __init__.py lets tests import shared fixtures. |

## How a rule works

A regular expression describes a text pattern. For example, `(?:registration|training) fees?` matches either type of fee and allows a plural. The match preserves original spelling. Nearby words such as “never” can reverse the meaning. A separate check recognizes “registration fee is ₹0”. These checks are approximate.

For domains, the app removes email addresses from the website search so an email alone cannot count as a company site. It compares registered domains, so jobs.example.co.in and hr.example.co.in share example.co.in. Free mail is scored separately to avoid automatically counting a second mismatch.

| ID | Trigger | Points |
|---|---|---:|
| R1 | Fee or deposit language after negation checks | 30, critical |
| R2 | Annualized upper salary at least ₹900,000 with easy-work wording | 20 |
| R3 | Listed free email service | 10 |
| R4 | No site in the text | 5 |
| R5 | Different company and non-free email domains | 15 |
| R6 | Distinct urgency phrases | 5 each, up to 10 |
| R7 | Messaging app only | 10 |
| R8 | Credentials or early identity request | 25 critical or 15 |
| R9 | Guaranteed selection or skipped interview | 10 |
| R10 | Vague work, exceptional perks, skipped selection and missing employer markers together | 10 |

₹75,000 monthly becomes ₹900,000 annually. Five LPA means five lakh per annum, or ₹500,000. An INR figure without a period is extracted but excluded from annual comparisons. The threshold is a demo choice with no labor-market calibration.

## Worked example

Paste “Design trainee at Cedar Example Labs. Apply immediately. Limited seats. Contact us via Telegram only. Company website: cedar.example Recruiter: jobs@outside.example”.

The website differs from the recruiter domain (+15). Two different pressure phrases add 5 each (+10). Telegram is exclusive (+10). The total is min(100, 15 + 10 + 10) = **35, Needs Verification**. Ask the employer whether the recruiter is authorized and request a company-channel interview. Removing “only” drops the score to 25. This demonstrates how one phrase can change the category without proving the job is genuine.

Scores from 0 through 29 mean Low Detected Risk, 30 through 59 mean Needs Verification and 60 through 100 mean High Risk. A separate example, “Share your OTP. example.com”, scores only 25 yet shows a critical warning. Always read warnings first.

## AI and security

The model receives an instruction and a JSON string containing ad text and rule names. The ad is treated as untrusted data. The SDK asks for structured JSON. Extra keys or unexpected types are rejected. Only descriptive fields are rendered, and no model action or URL is executed. Rate limits, missing keys and errors all leave the local score intact.

A signed session cookie identifies a browser. Every query includes its owner ID. A parameter such as ? sends the search term separately from SQL syntax. Jinja escapes HTML. CSRF tokens help prevent a different site from submitting an unwanted deletion. These controls have limits, including shared-device access and plaintext database storage. Use fictional data for interviews.
