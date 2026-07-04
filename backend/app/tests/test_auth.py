import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app


@pytest.mark.asyncio
async def test_register_and_me():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        response = await client.post("/api/v1/auth/register", json={"email": "admin@example.com", "full_name": "Admin User", "password": "Password123!", "role": "admin"})
        assert response.status_code in {200, 409}
        login = await client.post("/api/v1/auth/login", json={"email": "admin@example.com", "password": "Password123!"})
        assert login.status_code == 200
        token = login.json()["access_token"]
        me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert me.status_code == 200
        assert me.json()["email"] == "admin@example.com"
