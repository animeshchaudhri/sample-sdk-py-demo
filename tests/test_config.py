from support_assistant.config import Settings


def test_defaults():
    s = Settings(_env_file=None)
    assert s.service_name == "support-assistant"
    assert s.model
    assert s.evalkit_url.startswith("https://")


def test_env_override(monkeypatch):
    monkeypatch.setenv("SERVICE_NAME", "custom-svc")
    s = Settings(_env_file=None)
    assert s.service_name == "custom-svc"
