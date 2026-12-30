from flask import Flask, render_template
from flask_wtf import CSRFProtect
import config

app = Flask(__name__)
app.config.from_object(config)
CSRFProtect(app)

from collections import deque
import secrets
import time
from threading import Lock
from flask import request, session, redirect, url_for, abort, send_file
from werkzeug.exceptions import HTTPException
from scorer import analyze, category
import database as db
from gemini import explain
from utils import clean, extract_file
from report_generator import report

db.init(app.config["DATABASE"])
samples = {k: (config.ROOT / "sample_data" / (k+"_job.txt")).read_text(encoding="utf8").strip()
           for k in ("suspicious","legitimate","ambiguous")}
levels = [category(i) for i in (0,30,60)]
recent = deque()
lock = Lock()

def owner():
    return session.setdefault("owner", secrets.token_urlsafe(32))

def path():
    return app.config["DATABASE"]

@app.before_request
def throttle():
    # Shared process budget for resource-heavy operations in a small demo.
    if request.endpoint in ("check","extract","download") and not app.testing:
        with lock:
            now = time.monotonic()
            while recent and recent[0] <= now - 60:
                recent.popleft()
            if len(recent) >= 30:
                abort(429)
            recent.append(now)

@app.after_request
def headers(response):
    response.headers.update({"X-Content-Type-Options":"nosniff","Cache-Control":"no-store",
        "Referrer-Policy":"no-referrer","Content-Security-Policy":
        "default-src 'self'; img-src 'self' data:; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'"})
    return response

@app.get("/")
def home():
    return render_template("index.html", samples=samples, text="", kind="Text")

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/extract")
def extract():
    try:
        text, kind = extract_file(request.files.get("file"))
    except ValueError as exc:
        return render_template("error.html", message=str(exc)), 400
    return render_template("index.html", samples=samples, text=text, kind=kind)

@app.post("/check")
def check():
    kind = request.form.get("kind","Text")
    if kind not in ("PDF","Image","Text"):
        abort(400)
    try:
        text = clean(request.form.get("text",""))
    except ValueError as exc:
        return render_template("error.html", message=str(exc)), 400
    r = analyze(text)
    ai = explain(text,r["findings"]) if request.form.get("ai") == "yes" else None
    key = db.save(path(),owner(),kind,text,r,ai)
    return redirect(url_for("result",key=key),303)

def record(key):
    return db.get(path(),owner(),key) or abort(404)

@app.get("/result/<int:key>")
def result(key):
    row = record(key)
    return render_template("result.html", row=row, r=row["result"])

@app.get("/history")
def history():
    q = request.args.get("q","").strip()[:100]
    level = request.args.get("level","")
    return render_template("history.html", rows=db.history(path(),owner(),q,level), levels=levels, q=q, level=level)

@app.post("/history/<int:key>/delete")
def delete(key):
    if not db.delete(path(),owner(),key):
        abort(404)
    return redirect(url_for("history"),303)

@app.post("/history/clear")
def clear():
    if request.form.get("confirm") != "yes":
        abort(400)
    db.clear(path(),owner())
    return redirect(url_for("history"),303)

@app.get("/report/<int:key>")
def download(key):
    return send_file(report(record(key)), mimetype="application/pdf", as_attachment=True,
                     download_name=f"Job-check-{key}.pdf")

@app.get("/about")
def about():
    return render_template("about.html")

@app.errorhandler(HTTPException)
@app.errorhandler(500)
def error(exc):
    messages = {400:"Check your input or reload the form to refresh your session.",
                404:"This page or analysis is unavailable in your session.",
                413:"The upload is too large. Choose a file up to 5 MB.",
                429:"The demo is busy. Try again in a minute."}
    return render_template("error.html", message=messages.get(exc.code,"Unable to complete this request. Please try again.")), exc.code

if __name__ == "__main__":
    app.run(debug=False)
