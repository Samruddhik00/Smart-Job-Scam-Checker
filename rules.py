"""English recruitment indicators. Never fetch a domain from the ad."""
import re
import tldextract

extract = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None, include_psl_private_domains=True)
DOMAIN = r"(?:[a-z0-9-]{1,63}\.)+[a-z]{2,24}\b"
EMAIL = re.compile(r"[\w.+-]{1,64}@(" + DOMAIN + ")", re.I)
SITE = re.compile(r"(?<![\w@.-])(?:https?://)?(" + DOMAIN + ")", re.I)
FREE = {"gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "rediffmail.com"}
NUMBER = r"(?:\d{1,3}(?:,\d{2})?,\d{3}|\d{1,3}(?:,\d{3}){2}|\d{1,8})(?:\.\d{1,2})?"
CURRENCY = r"(?:₹|rs\.?|inr)"
SALARY = re.compile(
    rf"(?<![\w,])(?P<currency>{CURRENCY})?\s{{0,3}}(?P<low>{NUMBER})"
    rf"(?:\s*(?:-|–|to)\s*{CURRENCY}?\s*(?P<high>{NUMBER}))?(?![\d,]\d|\d)"
    r"\s*(?P<unit>lpa\b|lakhs?\b(?:\s+per annum)?|(?:/|per\s+)?(?:monthly|month|mo|yearly|year|annum|annually|p\.a\.)\b)?", re.I)
EASY = r"no (?:prior )?(?:experience|qualifications?|skills?)(?: (?:needed|required))?|very little work|guaranteed high income|easy money|only [12] hours?(?: a day| daily)"
FEE = r"(?:registration|processing|training|interview|joining|application) fees?|(?:security|refundable) deposit|upfront payment|pay (?:a |the )?fee|pay (?:\S+ )?before joining|(?:pay|payment)(?: \S+){0,2} (?:upfront|in advance)|direct joining after payment|immediate payment required"
SECRET = r"(?:otps?|one[- ]time passwords?|bank (?:account )?(?:credentials|login|password)|upi pins?|credit card (?:details|number)|passwords?|payment authentication (?:details|codes?)|cvv)"
REQUEST = r"(?:send|provide|submit|share|enter|give|forward|upload|disclose|need|require|asking for|request)\b"
URGENCY = ["limited seats", "today only|offer expires today", "immediate payment required",
           "apply immediately", "hurry", "last chance"]


def salaries(text):
    """Keep unqualified INR figures separate from comparable annual salaries."""
    results = []
    for m in SALARY.finditer(text):
        unit = (m["unit"] or "").lower()
        prefix = text[:m.start()].lower()[-45:]
        if re.search(r"(?:phone|mobile|contact|(?:job )?id|date|deposit|fee|pay)\s*[:#-]?\s*$", prefix):
            continue
        if not unit and not m["currency"]:
            continue
        low, high = [float(x.replace(",", "")) for x in (m["low"], m["high"] or m["low"])]
        if unit.startswith("l"):
            period, factor = "annual", 100000
        elif "mo" in unit:
            period, factor = "monthly", 12
        elif unit:
            period, factor = "annual", 1
        else:
            period, factor = "unknown", None
        results.append(dict(evidence=m[0].strip(), period=period, low=low, high=high,
                            annual_max=high * factor if factor else None))
    return results


def matches(text, pattern):
    """Skip negated phrases within the same short clause."""
    for m in re.finditer(r"\b(?:" + pattern + r")\b", text, re.I):
        before = re.split(r"[.;!?\n]|\b(?:but|however)\b", text[max(0, m.start()-65):m.start()], flags=re.I)[-1]
        after = text[m.end():m.end()+36]
        before = re.sub(r"\bno (?:interview|experience|qualifications?) (?:required|needed)\b", "", before, flags=re.I)
        if re.search(r"\b(?:no|never|not|without|zero|don't|won't|avoid|free of)\b(?:[\s:-]+\w+){0,6}[\s:-]*$", before, re.I):
            continue
        if re.match(r"\s*(?:(?:is|are) )?(?:not required|waived|nil|zero|(?:[:=] *)?(?:(?:₹|rs\.?|inr) *)?0\b)", after, re.I):
            continue
        yield m[0]


def finding(code, name, description, points, evidence, action, critical=False):
    severity = "Critical" if critical else "Strong" if points >= 15 else "Context"
    return dict(id=code, name=name, description=description, points=points,
                evidence=evidence, severity=severity, action=action)


def payment(text):
    fee = next(matches(text, FEE), None)
    if fee:
        return finding("R1", "Upfront payment", "A fee or deposit is mentioned in the hiring process.",
                       30, fee, "Pause any payment and confirm the policy with the employer independently.", True)


def salary(text):
    easy = next(matches(text, EASY), None)
    for amount in salaries(text):
        if easy and (amount["annual_max"] or 0) >= 900000:
            return finding("R2", "High pay for minimal requirements", "The quoted pay reaches ₹9 lakh annually alongside an easy-work claim.",
                           20, amount["evidence"] + " • " + easy, "Ask for the role, hours and written compensation breakdown.")


def root(domain):
    return extract(domain).top_domain_under_public_suffix or domain


def contacts(text):
    emails = list(EMAIL.finditer(text))
    sites = list(SITE.finditer(EMAIL.sub(lambda m: " " * len(m[0]), text)))
    free = next((m for m in emails if m[1].lower() in FREE), None)
    if free:
        yield finding("R3", "Personal email service", "Small businesses may also use free email providers.",
                      10, free[0], "Confirm the recruiter's identity using an independent company contact.")
    if not sites:
        yield finding("R4", "Website omitted", "This ad does not list a website.", 5,
                      "No website found in the submitted text", "Look up the employer's official careers page.")
    else:
        site = next((s for s in sites if re.search(r"(?:website|site)\s*:?\s*$", text[:s.start()], re.I)), sites[0])
        for email in emails:
            domain = email[1].lower()
            if domain not in FREE and root(domain) != root(site[1].lower()):
                yield finding("R5", "Potential domain mismatch", "The recruiter and listed website use different base domains. Agencies may use their own domain.",
                              15, email[0] + " • " + site[0], "Ask the company whether this agency or domain is authorized.")
                break


def urgency(text):
    hits = [h for p in URGENCY if (h := next(matches(text, p), None))]
    if hits:
        return finding("R6", "Time pressure", "The wording pushes for a fast decision.", min(10, 5 * len(hits)),
                       " • ".join(hits), "Take time to confirm the deadline through an independent channel.")


def messaging(text):
    channel = r"(?:whatsapp|telegram)(?: (?:or|and) (?:whatsapp|telegram))?"
    hit = next(matches(text, rf"(?:only|exclusively) (?:(?:via|on|through|by|using) )?{channel}|{channel}[ -](?:only|exclusively)"), None)
    if hit:
        return finding("R7", "Messaging-only contact", "Recruitment appears restricted to a messaging app.", 10,
                       hit, "Request an interview through an official company channel.")


def sensitive(text):
    hit = next(matches(text, rf"{REQUEST}[^.!?;\n]{{0,48}}?\b{SECRET}|{SECRET} (?:is |are )?(?:required|needed|mandatory)"), None)
    if hit:
        return finding("R8", "Private credentials requested", "Authentication information could give someone access to your account.",
                       25, hit, "Do not share passwords, OTPs, card details or PINs with a recruiter.", True)
    for clause in re.split(r"[.!?;\n]", text):
        hit = next(matches(clause, rf"{REQUEST}[^.;]{{0,45}}?\b(?:aadhaa?r|bank account (?:number|details))"), None)
        if hit and not re.search(r"(?:after (?:hiring|selection|verification|joining)|during onboarding|for payroll)", clause, re.I):
            return finding("R8", "Early identity request", "The request lacks clear onboarding context.", 15,
                           hit, "Confirm the offer and secure onboarding process before sharing identity documents.")


def selection(text):
    hit = next(matches(text, r"guaranteed (?:job|selection)|no interview(?: required)?|direct joining after payment|100% job guarantee"), None)
    if hit:
        return finding("R9", "Selection without screening", "The ad promises selection or skips an interview.", 10,
                       hit, "Ask who will assess your qualifications and how.")


def process(text):
    vague = next(matches(text, r"simple tasks?|easy work|work from anywhere|basic online work"), None)
    benefit = next(matches(text, r"unlimited (?:income|earnings)|huge bonuses|earn big|instant riches"), None)
    if vague and benefit and selection(text) and not (SITE.search(text) or EMAIL.search(text) or re.search(r"\b(company|employer|ltd|inc|llp|pvt)\b", text, re.I)):
        return finding("R10", "Unclear hiring process", "Vague work and large benefits accompany little screening and no clear employer markers.",
                       10, vague + " • " + benefit, "Request a legal employer name, detailed duties and selection process.")


def detect(text):
    return [x for x in [payment(text), salary(text), *contacts(text), urgency(text),
                        messaging(text), sensitive(text), selection(text), process(text)] if x]
