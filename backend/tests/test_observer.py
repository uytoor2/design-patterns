import inspect
from datetime import datetime, timezone, timedelta
from infrastructure.db import get_db
from infrastructure.persistence.models import LocationRow, ZoneRow, DeviceRow, ActuatorStateRow
from infrastructure.persistence.alert_repository import AlertRepository
from application.alerts.subscribers import build_event_bus
from application.commands.service import CommandService
from application.commands.dto import CommandRequestDto
from application.devices.state_service import ActuatorStateService
from domain.events.events import ReadingCreated


def test_publishers_do_not_import_alert_repository():
    import application.commands.service as cmd_mod
    import application.devices.state_service as state_mod

    assert "AlertRepository" not in inspect.getsource(cmd_mod)
    assert "AlertRepository" not in inspect.getsource(state_mod)


def test_threshold_crossed_creates_zone_scoped_alert():
    db = next(get_db())
    try:
        loc = LocationRow(name="Observer Site")
        db.add(loc)
        db.flush()

        bench1 = ZoneRow(
            location_id=loc.id,
            name="Bench 1",
            moisture_threshold_low=0.20,
            moisture_threshold_high=0.50,
        )
        bench2 = ZoneRow(
            location_id=loc.id,
            name="Bench 2",
            moisture_threshold_low=0.20,
            moisture_threshold_high=0.50,
        )
        db.add_all([bench1, bench2])
        db.flush()

        sensor = DeviceRow(
            device_type="moisture_sensor",
            role="sensor",
            display_name="Bench 1 Moisture",
            location_id=loc.id,
            zone_id=bench1.id,
            tracking_enabled=True,
        )
        db.add(sensor)
        db.commit()

        bus = build_event_bus(db)
        bus.publish(
            ReadingCreated(
                device_id=sensor.id,
                location_id=loc.id,
                zone_id=bench1.id,
                value=0.10,
                unit="vwc",
                source="manual",
                recorded_at=datetime.now(timezone.utc),
            )
        )

        repo = AlertRepository(db)
        bench1_alerts = repo.list_alerts(zone_id=bench1.id)
        bench2_alerts = repo.list_alerts(zone_id=bench2.id)

        assert len(bench1_alerts) == 1
        assert bench1_alerts[0].event_type == "threshold.crossed"
        assert bench1_alerts[0].severity == "warning"
        assert bench1_alerts[0].message == "Moisture below zone low"
        assert len(bench2_alerts) == 0
    finally:
        db.close()


def test_unassigned_pump_command_failed_and_error_state_alerts():
    db = next(get_db())
    try:
        pump = DeviceRow(
            device_type="water_pump",
            role="actuator",
            display_name="Unassigned Seeded Pump",
            location_id=None,
            zone_id=None,
        )
        db.add(pump)
        db.flush()

        # Running > 30 mins triggers MaxRunTimeExceededError on stop_pump
        db.add(
            ActuatorStateRow(
                device_id=pump.id,
                state="running",
                updated_at=datetime.now(timezone.utc) - timedelta(minutes=35),
            )
        )
        db.commit()

        bus = build_event_bus(db)
        cmd_service = CommandService(db, bus=bus)
        cmd_service.submit_command(
            CommandRequestDto(command_type="stop_pump", device_id=pump.id, payload={})
        )

        state_service = ActuatorStateService(db, bus=bus)
        state_service.transition_state(pump.id, "error")

        repo = AlertRepository(db)
        alerts = repo.list_alerts(limit=10)
        device_alerts = [a for a in alerts if a.device_id == pump.id]

        cmd_alert = next(a for a in device_alerts if a.event_type == "command.failed")
        assert cmd_alert.location_id is None
        assert cmd_alert.zone_id is None
        assert cmd_alert.severity == "warning"
        assert cmd_alert.message == "Max run time exceeded"

        state_alert = next(a for a in device_alerts if a.event_type == "state.changed")
        assert state_alert.location_id is None
        assert state_alert.zone_id is None
        assert state_alert.severity == "critical"
        assert state_alert.message == "Actuator entered error"
    finally:
        db.close()