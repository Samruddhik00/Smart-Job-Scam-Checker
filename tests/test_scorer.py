from scorer import analyze, category

def test_boundaries():
    assert [category(i) for i in (0,29,30,59,60,100)] == ["Low Detected Risk"]*2+["Needs Verification"]*2+["High Risk"]*2

def test_duplicate():
    assert analyze("Hurry hurry hurry. Training fee. Training fee.")["score"] == 40

def test_warning():
    r = analyze("Share your password. acme.com")
    assert r["score"] == 25 and r["warnings"]

def test_cap():
    assert analyze("Share OTP! Hurry! Limited seats. WhatsApp only. Registration fee! Guaranteed job. Easy money ₹100000 monthly. a@gmail.com")["score"] == 100
