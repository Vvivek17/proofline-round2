"""Test-wide guards.

The suite must never touch a live model provider: that would spend the team's
quota, make results depend on the network, and turn a green run into a
meaningless one. Every test starts with providers cleared; tests that need a
provider set their own fake key and stub the HTTP call.
"""
import pytest


@pytest.fixture(autouse=True)
def _no_live_model_providers(monkeypatch):
    for var in (
        "GEMINI_API_KEY",
        "OPENAI_API_KEY",
        "SUPABASE_URL",
        "SUPABASE_ANON_KEY",
        "SUPABASE_SERVICE_ROLE_KEY",
    ):
        monkeypatch.delenv(var, raising=False)
    yield
