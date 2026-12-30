import database as db
from scorer import analyze

def test_history(tmp_path):
    path = tmp_path/"test.db"
    db.init(path)
    for text in ["Developer","Training fee","QA"]:
        key = db.save(path,"a","Text",text,analyze(text),None)
    assert db.history(path,"a")[0]["id"] == key
    assert len(db.history(path,"a","FEE","Needs Verification")) == 1
    assert db.get(path,"a",key)["job_text"] == "QA"
    assert not db.history(path,"a","' OR 1=1 --")
    assert not db.delete(path,"b",key)
    assert db.delete(path,"a",key)
    assert not db.get(path,"a",key)
    db.clear(path,"a")
    assert not db.history(path,"a")
