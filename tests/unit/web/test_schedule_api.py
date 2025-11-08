import pytest
from schedule.interfaces.web import create_app
from unittest.mock import patch

@pytest.fixture
def client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()

def test_build_200(client):
    with patch("schedule.interfaces.web.di_container.get_service") as mock:
        from schedule.model import BuildResponseDTO
        mock.return_value.build.return_value = BuildResponseDTO(file_bytes=b"fake xlsx")
        resp = client.post("/api/schedule/build", json={
            "week": 10,
            "days": [2,3],
            "need_per_cell": 2
        })
        assert resp.status_code == 200
        assert resp.json["code"] == 0
        assert "fileUrl" in resp.json["data"]