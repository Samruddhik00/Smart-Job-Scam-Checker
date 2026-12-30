import pytest
from rules import salaries, detect

@pytest.mark.parametrize("text,ids", [
    ("Registration fee required", {"R1","R4"}),
    ("No registration fee required", {"R4"}),
    ("We never ask for a training fee.", {"R4"}),
    ("Contact me@gmail.com", {"R3","R4"}),
    ("jobs@hr.acme.co.in careers.acme.co.in", set()),
    ("jobs@acme.com acme-careers.xyz", {"R5"}),
    ("Apply now via WhatsApp", {"R4"}),
    ("Hurry! WhatsApp only", {"R6","R7","R4"}),
    ("Share your OTP", {"R8","R4"}),
    ("Never share your OTP", {"R4"}),
    ("Submit Aadhaar during onboarding", {"R4"}),
    ("Send Aadhaar before interview", {"R8","R4"}),
    ("No interview required. Simple tasks. Unlimited income", {"R4","R9","R10"}),
    ("10 lakhs per annum. No experience required", {"R2","R4"}),
    ("Engineer 30 LPA", {"R4"})])
def test_rules(text, ids):
    assert {f["id"] for f in detect(text)} == ids

@pytest.mark.parametrize("text,annual", [("₹50,000 per month",600000),("Rs. 75,000 monthly",900000),
    ("INR 100000",None),("5 LPA",500000),("10 lakhs per annum",1000000),("₹60,000–₹90,000/month",1080000)])
def test_salary(text, annual):
    assert salaries(text)[0]["annual_max"] == annual

def test_numbers():
    assert salaries("Phone +91 9876543210 job ID 12345678 date 12/04/2026") == []

@pytest.mark.parametrize("ad,flag",[
    ("No experience required pay registration fee",True),
    ("No interview required. Pay a fee",True),
    ("The registration fee is ₹0",False),
    ("We never require upfront payment",False),
    ("No registration fee but pay a security deposit",True),
])
def test_payment_context(ad,flag):
    assert any(f["id"]=="R1" for f in detect(ad)) == flag
