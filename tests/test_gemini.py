import json
import pytest
from unittest.mock import patch
import gemini

def test_missing(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert gemini.explain("ad", []) is None

@pytest.mark.parametrize("mode", ["ok","timeout","invalid","format","api"])
def test_response(monkeypatch, mode):
    monkeypatch.setenv("GEMINI_API_KEY", "fake")
    monkeypatch.setenv("GEMINI_MODEL", "mock")
    expected = dict(summary="Check", recommendation="Pause", risk_level="low",
                    **{k: [] for k in gemini.LISTS})
    with patch("gemini.genai.Client") as mock:
        call = mock.return_value.__enter__.return_value.models.generate_content
        call.return_value.text = {"invalid":"bad", "format":"{}"}.get(mode,json.dumps(expected))
        call.side_effect = {"timeout":TimeoutError(), "api":RuntimeError()}.get(mode)
        result = gemini.explain("a@gmail.com 9000000000", [])
        assert result == (expected if mode=="ok" else None)
        assert "a@gmail.com" not in call.call_args.kwargs["contents"]

def test_sdk_configuration(monkeypatch):
    """Build a real client and schema locally, replacing only the generation method."""
    from google.genai.models import Models
    monkeypatch.setenv("GEMINI_API_KEY", "fake")
    monkeypatch.setenv("GEMINI_MODEL", "mock")
    with patch.object(Models,"generate_content") as call:
        call.return_value.text = "{}"
        assert gemini.explain("Ad",[]) is None
        assert call.call_args.kwargs["config"].response_mime_type == "application/json"
