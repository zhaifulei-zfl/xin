import pytest


@pytest.mark.anyio
async def test_create_water_level(client):
    data = {
        "station_id": 1,
        "time": "2025-06-01T08:00:00",
        "value": 12.5,
        "quality": "GOOD",
    }
    resp = await client.post("/api/observations/water-level", json=data)
    assert resp.status_code == 201
    result = resp.json()
    assert result["value"] == 12.5
    assert result["quality"] == "GOOD"


@pytest.mark.anyio
async def test_create_discharge(client):
    data = {
        "station_id": 1,
        "time": "2025-06-01T08:00:00",
        "value": 350.0,
    }
    resp = await client.post("/api/observations/discharge", json=data)
    assert resp.status_code == 201
    assert resp.json()["value"] == 350.0


@pytest.mark.anyio
async def test_create_rainfall(client):
    data = {
        "station_id": 1,
        "time": "2025-06-01T08:00:00",
        "value": 25.0,
        "interval": "1H",
    }
    resp = await client.post("/api/observations/rainfall", json=data)
    assert resp.status_code == 201
    assert resp.json()["value"] == 25.0


@pytest.mark.anyio
async def test_quality_report(client):
    resp = await client.get("/api/observations/quality-report", params={"station_id": 1})
    assert resp.status_code == 200
    result = resp.json()
    assert "total" in result
    assert "good" in result
