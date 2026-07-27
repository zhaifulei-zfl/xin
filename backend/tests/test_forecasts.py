import pytest


@pytest.mark.anyio
async def test_list_models(client):
    resp = await client.get("/api/forecasts/models")
    assert resp.status_code == 200
    models = resp.json()
    assert len(models) >= 3
    names = [m["name"] for m in models]
    assert "xinanjiang" in names
    assert "tank" in names
    assert "xgboost" in names


@pytest.mark.anyio
async def test_run_forecast_insufficient_data(client):
    """没有足够的观测数据时预报应报错"""
    resp = await client.post(
        "/api/forecasts/run",
        json={"station_id": 999, "model_name": "xinanjiang", "lead_time": 24},
    )
    assert resp.status_code == 400
