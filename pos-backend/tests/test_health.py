import pytest
from httpx import ASGITransport, AsyncClient

from app import main as main_module
from app.main import app


@pytest.mark.asyncio
async def test_health_returns_200_when_database_reachable(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_ping(_db: object) -> bool:
        return True

    monkeypatch.setattr(main_module, "ping_database", fake_ping)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "database": "reachable"}


@pytest.mark.asyncio
async def test_health_returns_503_when_database_unreachable(monkeypatch: pytest.MonkeyPatch) -> None:
    async def fake_ping(_db: object) -> bool:
        raise RuntimeError("connection refused")

    monkeypatch.setattr(main_module, "ping_database", fake_ping)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/health")

    assert response.status_code == 503
