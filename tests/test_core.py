
from harbor_master.core import keys


def test_keys_are_scrubbed(ident, monkeypatch):
    monkeypatch.setenv("OPENROUTER_API_KEY", "abcd1234efgh5678")
    out = keys.scrub("token abcd1234efgh5678 and sk-ant-REDACTEDREDACTEDREDACTED00")
    assert "abcd1234efgh5678" not in out and "sk-ant" not in out
