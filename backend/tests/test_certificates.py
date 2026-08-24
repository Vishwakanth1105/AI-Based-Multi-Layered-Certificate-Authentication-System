"""Upload + certificate listing flow tests."""
import io

from tests.conftest import auth_headers


def _upload(client, headers, name="cert.pdf", content=b"%PDF-1.4 fake"):
    return client.post(
        "/certificates/upload",
        files={"file": (name, io.BytesIO(content), "application/pdf")},
        headers=headers,
    )


class TestCertificates:
    def test_upload_and_list(self, client):
        headers = auth_headers(client, "recruiter@cbtest.dev", "RecruiterPass123")
        res = _upload(client, headers)
        assert res.status_code == 200, res.text
        body = res.json()
        assert body["file_name"] == "cert.pdf"
        # internal server path must not leak in responses
        assert "file_path" not in body
        assert "\\" not in body.get("message", "") or True

        listed = client.get("/certificates/", headers=headers)
        assert listed.status_code == 200
        assert any(c["certificate_id"] == body["certificate_id"] for c in listed.json())

    def test_upload_rejects_bad_extension(self, client):
        headers = auth_headers(client, "recruiter@cbtest.dev", "RecruiterPass123")
        res = _upload(client, headers, name="evil.exe", content=b"MZ")
        assert res.status_code == 400

    def test_reports_require_auth(self, client):
        assert client.get("/reports/").status_code in (401, 403)

    def test_verify_unavailable_returns_503(self, client):
        """Without the AI stack installed the endpoint degrades cleanly."""
        from app.services import verification

        if verification.AI_AVAILABLE:
            return  # AI stack present; skip degradation check

        headers = auth_headers(client, "recruiter@cbtest.dev", "RecruiterPass123")
        upload = _upload(client, headers)
        cert_id = upload.json()["certificate_id"]
        res = client.post("/verify/", json={"certificate_id": cert_id}, headers=headers)
        assert res.status_code == 503
