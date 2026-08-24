"""Security-critical auth behavior tests."""
from tests.conftest import auth_headers


class TestRegistration:
    def test_register_returns_token(self, client):
        res = client.post(
            "/auth/register",
            json={"name": "New User", "email": "new1@cbtest.dev", "password": "Password123"},
        )
        assert res.status_code == 201
        body = res.json()
        assert body["access_token"]
        assert body["user"]["role"] == "recruiter"

    def test_register_forces_recruiter_role(self, client):
        """Even if a role field is smuggled into the payload, the server must ignore it."""
        res = client.post(
            "/auth/register",
            json={"name": "Sneaky", "email": "sneaky@cbtest.dev", "password": "Password123", "role": "admin"},
        )
        assert res.status_code == 201
        # extra fields are ignored by the schema; role must be recruiter
        me = client.get("/auth/me", headers={"Authorization": f"Bearer {res.json()['access_token']}"})
        assert me.json()["role"] == "recruiter"

    def test_register_duplicate_email_rejected(self, client):
        payload = {"name": "Dup", "email": "dup@cbtest.dev", "password": "Password123"}
        assert client.post("/auth/register", json=payload).status_code == 201
        assert client.post("/auth/register", json=payload).status_code == 400


class TestLogin:
    def test_login_correct_password(self, client):
        res = client.post("/auth/login", json={"email": "recruiter@cbtest.dev", "password": "RecruiterPass123"})
        assert res.status_code == 200

    def test_login_wrong_password_rejected(self, client):
        res = client.post("/auth/login", json={"email": "recruiter@cbtest.dev", "password": "wrong-password"})
        assert res.status_code == 401

    def test_login_unknown_email_rejected_no_auto_create(self, client):
        """Previously dev-mode auto-created admins for unknown emails. Must never happen."""
        res = client.post("/auth/login", json={"email": "ghost@cbtest.dev", "password": "whatever123"})
        assert res.status_code == 401
        assert res.json()["detail"] == "Incorrect email or password"

    def test_generic_error_does_not_leak_user_existence(self, client):
        wrong_pw = client.post("/auth/login", json={"email": "recruiter@cbtest.dev", "password": "badbadbad"})
        no_user = client.post("/auth/login", json={"email": "nouser@cbtest.dev", "password": "badbadbad"})
        assert wrong_pw.json() == no_user.json()


class TestRoleGating:
    def test_admin_endpoints_require_admin(self, client):
        headers = auth_headers(client, "recruiter@cbtest.dev", "RecruiterPass123")
        assert client.get("/admin/users", headers=headers).status_code == 403

    def test_admin_endpoints_allow_admin(self, client):
        headers = auth_headers(client, "admin@cbtest.dev", "AdminPass123")
        res = client.get("/admin/users", headers=headers)
        assert res.status_code == 200
        emails = [u["email"] for u in res.json()]
        assert "admin@cbtest.dev" in emails

    def test_protected_requires_token(self, client):
        assert client.get("/certificates/").status_code in (401, 403)
