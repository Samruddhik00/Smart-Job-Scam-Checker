from io import BytesIO
import re
import pytest
import app as web
from tests.test_extract import pdf, picture
from pdf_reader import read_pdf

@pytest.fixture
def client(tmp_path, monkeypatch):
    path = tmp_path/"history.db"
    monkeypatch.setitem(web.app.config,"DATABASE",path)
    monkeypatch.setitem(web.app.config,"TESTING",True)
    web.db.init(path)
    return web.app.test_client()

def post(client,url,data):
    token = re.search(rb'name="csrf_token" value="([^"]+)"',client.get("/").data)[1].decode()
    return client.post(url,data=dict(data,csrf_token=token),follow_redirects=True)

def test_pages(client):
    for url in ("/","/about","/health","/history"):
        assert client.get(url).status_code == 200
    assert client.post("/check",data={"text":"ad"}).status_code == 400

@pytest.mark.parametrize("text",["","   ","x"*12001])
def test_empty(client,text):
    assert post(client,"/check",{"text":text}).status_code == 400

@pytest.mark.parametrize("name,data",[("x.exe",b"hi"),("x.pdf",b"bad"),("a.jpg",picture()),("a.png",b"bad"),("x.pdf",b"x"*5242881)])
def test_upload(client,name,data):
    assert post(client,"/extract",{"file":(BytesIO(data),name)}).status_code == 400

def test_request_limit(client):
    assert post(client,"/extract",{"file":(BytesIO(b"x"*6400000),"big.pdf")}).status_code == 413

def test_review(client):
    response = post(client,"/extract",{"file":(BytesIO(pdf(["First","Second"])),"doc.pdf")})
    assert b"First" in response.data and b"Second" in response.data and b"textarea" in response.data
    assert b"No matching" in client.get("/history").data

@pytest.mark.parametrize("sample,score",[("suspicious",100),("legitimate",0),("ambiguous",35),("gmail",15),("experienced",0),("no_fee",0)])
def test_samples(client,sample,score):
    text = (web.config.ROOT/"sample_data"/(sample+"_job.txt")).read_text(encoding="utf8")
    response = post(client,"/check",{"text":text})
    assert response.status_code == 200
    assert f"{score}<small>/100".encode() in response.data
    assert b"AI contextual analysis is currently unavailable" in response.data
    assert f"{score}/100" in read_pdf(client.get("/report/1").data)

def test_isolation(client):
    response = post(client,"/check",{"text":"<script>alert(1)</script> Share your OTP"})
    assert b"<script>" not in response.data and b"Critical warning" in response.data
    other = web.app.test_client()
    for route in ("/result/1","/report/1"):
        assert other.get(route).status_code == 404
    assert b"OTP" not in other.get("/history").data
    assert post(other,"/history/1/delete",{}).status_code == 404
    assert post(client,"/history/clear",{}).status_code == 400
    assert b"OTP" in client.get("/history").data
    assert b"No matching" in post(client,"/history/clear",{"confirm":"yes"}).data

def test_ai(client,monkeypatch):
    monkeypatch.setattr(web,"explain",lambda *_: {"summary":"<b>Check</b>","positive_indicators":["Evidence "*120]*6})
    response = post(client,"/check",{"text":"Hiring. example.com","ai":"yes"})
    assert b"&lt;b&gt;" in response.data and b"0<small>/100" in response.data
    assert "Evidence" in read_pdf(client.get("/report/1").data)
