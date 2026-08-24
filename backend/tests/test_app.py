"""App boot + health endpoint tests."""
import os


class TestHealth:
    def test_root(self, client):
        res = client.get("/")
        assert res.status_code == 200
        assert res.json()["name"] == "CredBuddy API"

    def test_health_reports_db_and_ai(self, client):
        res = client.get("/health")
        assert res.status_code == 200
        body = res.json()
        assert body["database"] in ("connected", "unavailable")
        assert isinstance(body["ai_available"], bool)

    def test_unknown_route_is_404(self, client):
        res = client.get("/definitely-not-a-route")
        assert res.status_code == 404


class TestConfig:
    def test_jwt_secret_is_required(self):
        """Settings must fail without JWT_SECRET_KEY (no silent fallback)."""
        import importlib

        saved = os.environ.pop("JWT_SECRET_KEY", None)
        try:
            from app.core.config import Settings

            import pytest  # type: ignore

            with pytest.raises(Exception):
                Settings(_env_file=None)
        finally:
            if saved:
                os.environ["JWT_SECRET_KEY"] = saved
