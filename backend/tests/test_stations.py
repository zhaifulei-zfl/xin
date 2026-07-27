import pytest


@pytest.mark.anyio
async def test_list_stations_empty(client):
    resp = await client.get("/api/stations")
    assert resp.status_code == 200
    assert resp.json() == []


@pytest.mark.anyio
async def test_create_station(client):
    data = {
        "code": "SW001",
        "name": "测试水文站",
        "type": "HYDROLOGIC",
        "river": "测试河",
        "longitude": 116.0,
        "latitude": 32.0,
    }
    resp = await client.post("/api/stations", json=data)
    assert resp.status_code == 201
    result = resp.json()
    assert result["code"] == "SW001"
    assert result["name"] == "测试水文站"
    assert result["type"] == "HYDROLOGIC"
    assert "id" in result


@pytest.mark.anyio
async def test_get_station(client):
    data = {
        "code": "SW002",
        "name": "测试站2",
        "type": "METEOROLOGIC",
        "longitude": 120.0,
        "latitude": 30.0,
    }
    create_resp = await client.post("/api/stations", json=data)
    station_id = create_resp.json()["id"]

    resp = await client.get(f"/api/stations/{station_id}")
    assert resp.status_code == 200
    assert resp.json()["name"] == "测试站2"


@pytest.mark.anyio
async def test_update_station(client):
    data = {
        "code": "SW003",
        "name": "原始名称",
        "type": "RAINFALL",
        "longitude": 110.0,
        "latitude": 35.0,
    }
    create_resp = await client.post("/api/stations", json=data)
    station_id = create_resp.json()["id"]

    resp = await client.put(f"/api/stations/{station_id}", json={"name": "更新名称"})
    assert resp.status_code == 200
    assert resp.json()["name"] == "更新名称"


@pytest.mark.anyio
async def test_delete_station(client):
    data = {
        "code": "SW004",
        "name": "待删除站",
        "type": "RAINFALL",
        "longitude": 115.0,
        "latitude": 33.0,
    }
    create_resp = await client.post("/api/stations", json=data)
    station_id = create_resp.json()["id"]

    resp = await client.delete(f"/api/stations/{station_id}")
    assert resp.status_code == 204

    resp = await client.get(f"/api/stations/{station_id}")
    assert resp.status_code == 404


@pytest.mark.anyio
async def test_duplicate_code_rejected(client):
    data = {
        "code": "SW005",
        "name": "站点A",
        "type": "HYDROLOGIC",
        "longitude": 110.0,
        "latitude": 30.0,
    }
    await client.post("/api/stations", json=data)
    resp = await client.post("/api/stations", json={**data, "name": "站点B"})
    assert resp.status_code == 400
