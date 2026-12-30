# Run on Windows in VS Code

## 1. Extract once

Save Smart-Job-Scam-Checker.zip to Downloads. In PowerShell, use an empty destination on D. The ZIP already contains the project folder. Change the drive or source if needed.

```powershell
Expand-Archive -LiteralPath "$HOME\Downloads\Smart-Job-Scam-Checker.zip" -DestinationPath D:\
Set-Location D:\Smart-Job-Scam-Checker
Get-ChildItem
code .
```

If code is unavailable, open VS Code manually, choose File → Open Folder and select D:\Smart-Job-Scam-Checker. You should see app.py directly. Choose Terminal → New Terminal, then PowerShell.

## 2. Prepare Python

Use Python 3.12 (tested) or 3.11. If missing, install Python from https://www.python.org/downloads/windows/ with the launcher and PATH option enabled and restart VS Code.

```powershell
Set-Location D:\Smart-Job-Scam-Checker
python --version
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_hex(32))"
```

If the default Python differs, replace the creation command with `py -3.12 -m venv venv`. After activation the prompt normally starts with (venv). If scripts are blocked, skip activation and replace subsequent `python` commands with `.\venv\Scripts\python.exe`. No change to system execution policy is needed.

Open .env in VS Code. Paste the generated random value after SECRET_KEY= and save. Keep it private. Without a value the local server generates a new secret at startup and old sessions become inaccessible. Keep HTTPS_ONLY=0 on local HTTP. Only copy the template once to avoid replacing your settings.

## 3. First run without AI or OCR

```powershell
python app.py
```

Leave this terminal running. Open http://127.0.0.1:5000/ in your browser. SQLite creates instance/history.db automatically. You do not need PostgreSQL. Click Mixed signals and Analyze Job. Expect 35/100 and Needs Verification. Download the report. Open Analysis History and search for trainee. Stop the server with Ctrl+C before changing configuration.

## 4. Enable images if needed

The Python wrapper cannot run OCR alone. Follow the Windows installer link from the [Tesseract installation guide](https://tesseract-ocr.github.io/tessdoc/Installation.html), install the Windows build with English language data and note its executable path. With a typical installation, verify it in PowerShell.

```powershell
& 'C:\Program Files\Tesseract-OCR\tesseract.exe' --version
& 'C:\Program Files\Tesseract-OCR\tesseract.exe' --list-langs
```

Look for eng. In .env enter the actual path, using forward slashes as below.

```dotenv
TESSERACT_CMD=C:/Program Files/Tesseract-OCR/tesseract.exe
```

Leave this value empty if the executable is already on PATH. Restart Flask. Capture a short fictional job ad with Snipping Tool, save as PNG, choose Image → Extract text, correct mistakes and analyze.

## 5. Enable optional Gemini context

Sign in at [Google AI Studio](https://aistudio.google.com/apikey), choose or create a project and generate an API key. Select a text model available to that project that supports structured JSON generation. Use its exact model ID. Check quotas and pricing before use. Both settings are optional and must be filled for AI to run.

```dotenv
GEMINI_API_KEY=replace_with_your_private_key
GEMINI_MODEL=replace_with_your_model_id
```

Replace both example values or leave both lines blank. Never share the file, show the key in a demo or paste it into the web page. Restart Flask and check Include Gemini context on a fictional sample. Look for the summary and verification steps. Without consent or on failure, the dashboard still gives the rule findings.

## 6. Check every feature

- Compare all three sample buttons. Use Clear and paste the other examples from sample_data. Expected results are in README.md.
- Save an example from Word as a selectable-text PDF. Choose PDF, extract, correct and submit. Check that unrelated file types fail. Try the screenshot workflow above.
- Open a result from history, filter by category, delete one and confirm Clear history. Check that an incognito window cannot see the original history.
- Try About Project and http://127.0.0.1:5000/health. Verify that the report opens in a PDF viewer.
- Stop Flask and run the suite below. The real OCR test skips if Tesseract is absent. API calls are mocked.

```powershell
python -m pytest -q
```

## 7. Restart later

```powershell
Set-Location D:\Smart-Job-Scam-Checker
.\venv\Scripts\Activate.ps1
python app.py
```

Ctrl+C stops Flask. Use `deactivate` to leave the virtual environment.

## Common fixes

| Symptom | Action |
|---|---|
| Cannot find app.py | Run Get-Location and Get-ChildItem. Open the folder containing app.py. |
| Missing package | Run python -m pip --version and confirm its path includes the project venv. Reinstall requirements with that interpreter. |
| Permission denied creating venv | Close running Python processes using that venv. Create a fresh environment named .venv and use its matching path. |
| Port 5000 occupied | Run python -m flask --app app run --port 5001 and open http://127.0.0.1:5001/ |
| Stale form or session error | Allow cookies, reload the homepage and retry. Keep HTTPS_ONLY=0 locally. |
| No OCR text or OCR error | Check eng, the executable path and screenshot clarity. Restart after editing .env. |
| AI unavailable | Confirm opt-in, model access, key, internet connection, structured output support and quota. Rule-only operation remains available. |
| History disappeared | Use the original browser session. Clearing cookies or changing secrets cuts off access. Database rows can remain on disk. |
