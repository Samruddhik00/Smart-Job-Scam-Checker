from io import BytesIO
from xml.sax.saxutils import escape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

def report(row):
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, title="Smart Job Scam Checker", leftMargin=46,rightMargin=46)
    styles = getSampleStyleSheet()
    story = []

    def add(value, style="BodyText"):
        # Portable built-in PDF fonts cover Western text.
        text = str(value).replace("₹","INR ").encode("cp1252","replace").decode("cp1252")
        story.append(Paragraph(escape(text),styles[style]))

    r = row["result"]
    add("Smart Job Scam Checker","Title")
    add(f'{row["created_at"]} UTC   |   {row["input_type"]}   |   Report #{row["id"]}')
    add(f'{r["score"]}/100   {r["risk_level"]}',"Heading1")
    for warning in r["warnings"]:
        add("Critical warning — "+warning,"Heading3")
    add("Detected indicators","Heading2")
    if not r["findings"]:
        add("No configured indicators detected.")
    for f in r["findings"]:
        add(f'{f["name"]} (+{f["points"]})',"Heading3")
        add(f["description"])
        add("Evidence — "+f["evidence"])
    add("Verification steps","Heading2")
    for step in r["steps"]:
        add("- "+step)
    add("Gemini context","Heading2")
    if row["ai"]:
        for k,v in row["ai"].items():
            if k != "risk_level" and v:
                add(k.replace("_"," ").capitalize(),"Heading3")
                for item in v if isinstance(v,list) else [v]:
                    add(item)
    else:
        add("No AI review included.")
    story.append(Spacer(1,16))
    add("Manual heuristic only. This score is not a fraud probability or proof of authenticity. AI may be wrong. Verify independently.")
    doc.build(story)
    buf.seek(0)
    return buf
