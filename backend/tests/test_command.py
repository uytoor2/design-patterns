from infrastructure.db import get_db
from infrastructure.persistence.models import DeviceRow, ActuatorStateRow
from application.commands.dto import CommandRequestDto
from application.commands.service import CommandService


def test_illegal_command_rejected_logged():
    db = next(get_db())
    try:
        device = DeviceRow(
            device_type="water_pump",
            role="actuator",
            display_name="Test Pump Idle",
        )
        db.add(device)
        db.flush()

        db.add(ActuatorStateRow(device_id=device.id, state="idle"))
        db.commit()

        service = CommandService(db)
        log_dto, code = service.submit_command(
            CommandRequestDto(command_type="stop_pump", device_id=device.id, payload={})
        )

        assert code == 409
        assert log_dto.status == "rejected"

        state_row = db.query(ActuatorStateRow).filter(ActuatorStateRow.device_id == device.id).first()
        assert state_row.state == "idle"
    finally:
        db.close()


def test_start_pump_transitions_to_running():
    db = next(get_db())
    try:
        device = DeviceRow(
            device_type="water_pump",
            role="actuator",
            display_name="Test Pump Start",
        )
        db.add(device)
        db.flush()

        db.add(ActuatorStateRow(device_id=device.id, state="idle"))
        db.commit()

        service = CommandService(db)
        log_dto, code = service.submit_command(
            CommandRequestDto(command_type="start_pump", device_id=device.id, payload={})
        )

        assert code == 200
        assert log_dto.status == "success"

        state_row = db.query(ActuatorStateRow).filter(ActuatorStateRow.device_id == device.id).first()
        assert state_row.state == "running"
    finally:
        db.close()