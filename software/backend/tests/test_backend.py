from fastapi.testclient import TestClient

from app.db import init_db, insert_fault_event, insert_intervention, insert_telemetry_snapshot
from app.main import create_app


def test_health_and_per_table_sync(tmp_path):
    db_file = str(tmp_path / "test_p002.db")
    init_db(db_file)

    insert_intervention("2026-12-07T12:00:00Z", "weed", 0.88, 12.0, -5.0, db_path=db_file)
    insert_intervention("2026-12-07T12:00:05Z", "diseased_leaf", 0.79, -4.0, 2.0, db_path=db_file)
    insert_telemetry_snapshot(
        "2026-12-07T12:00:01Z", "AUTO_PATROL", 0.2, 0.0, 15.0, 800, 810, 1200, 1200, 11.9, db_path=db_file
    )
    insert_fault_event("2026-12-07T12:00:03Z", 1, "Watchdog timeout", db_path=db_file)

    app = create_app(db_path=db_file, enable_mqtt=False)
    with TestClient(app) as client:
        r_health = client.get("/api/health")
        assert r_health.status_code == 200
        assert r_health.json()["status"] == "ok"

        r_sync1 = client.get("/api/sync?after_int_id=0&after_tel_id=0&after_fault_id=0")
        assert r_sync1.status_code == 200
        data1 = r_sync1.json()
        assert len(data1["interventions"]) == 2
        assert len(data1["telemetry_snapshots"]) == 1
        assert len(data1["fault_events"]) == 1
        assert data1["cursors"] == {"after_int_id": 2, "after_tel_id": 1, "after_fault_id": 1}

        # Incremental sync should return empty when cursors are up to date
        r_sync2 = client.get("/api/sync?after_int_id=2&after_tel_id=1&after_fault_id=1")
        data2 = r_sync2.json()
        assert data2["interventions"] == []
        assert data2["telemetry_snapshots"] == []
        assert data2["fault_events"] == []
