from rules import detect

def category(score):
    return "Low Detected Risk" if score < 30 else "Needs Verification" if score < 60 else "High Risk"

def analyze(text):
    findings = list({f["id"]: f for f in detect(text)}.values())
    score = min(100, sum(f["points"] for f in findings))
    return dict(score=score, risk_level=category(score), findings=findings,
                warnings=[f["action"] for f in findings if f["severity"] == "Critical"],
                steps=[f["action"] for f in findings] + ["Find the vacancy independently on the employer’s careers page. A domain match alone proves nothing."])
