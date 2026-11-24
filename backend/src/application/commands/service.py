from sqlalchemy.orm import Session

from domain.commands.invoker import CommandInvoker, command_for
from domain.events.bus import EventBus
from domain.events.events import CommandFailed
from application.actuators.service import ActuatorExecutionService
from application.alerts.subscribers import build_event_bus
from application.devices.state_service import ActuatorStateService
from application.commands.dto import CommandRequestDto, CommandLogDto
from infrastructure.persistence.command_log_repository import CommandLogRepository
from infrastructure.persistence.models import DeviceRow


class DeviceNotActuatorError(LookupError):
    """Raised when device is missing or its role is not 'actuator'."""
    pass


class CommandService:
    def __init__(self, db: Session, bus: EventBus | None = None) -> None:
        self._db = db
        self._bus = bus or build_event_bus(db)
        self._log_repo = CommandLogRepository(db)
        self._state_service = ActuatorStateService(db, bus=self._bus)
        self._exec_service = ActuatorExecutionService(db)
        self._invoker = CommandInvoker()

    @staticmethod
    def _to_dto(row) -> CommandLogDto:
        return CommandLogDto(
            id=row.id,
            command_type=row.command_type,
            device_id=row.device_id,
            payload=row.payload,
            status=row.status,
            error_message=row.error_message,
            created_at=row.created_at,
        )

    def submit_command(self, dto: CommandRequestDto) -> tuple[CommandLogDto, int]:
        # 1. Verify device exists and is an actuator -> 404
        device = self._db.query(DeviceRow).filter(DeviceRow.id == dto.device_id).first()
        if not device or device.role != "actuator":
            raise DeviceNotActuatorError(f"Actuator device {dto.device_id} not found.")

        # 2. Build command object (unknown command_type -> ValueError -> 400, no row written)
        command = command_for(dto.command_type, dto.device_id, dto.payload)

        # 3. Guard check against current actuator state
        context = self._state_service.get_context(dto.device_id)
        if command.command_type not in context.allowed_commands:
            rejected_row = self._log_repo.create(
                command_type=command.command_type,
                device_id=dto.device_id,
                payload=command.payload,
                status="rejected",
                error_message=f"Command '{command.command_type}' is not allowed in state '{context.current_state_name}'.",
            )
            return self._to_dto(rejected_row), 409

        # 4. Execute via decorated ActuatorPort stack
        decorated_port = self._exec_service._build_decorated_port()
        try:
            self._invoker.run(command, decorated_port)
        except Exception as err:
            failed_row = self._log_repo.create(
                command_type=command.command_type,
                device_id=dto.device_id,
                payload=command.payload,
                status="failed",
                error_message=str(err),
            )
            self._bus.publish(
                CommandFailed(
                    device_id=device.id,
                    location_id=device.location_id,
                    zone_id=device.zone_id,
                    command_type=command.command_type,
                    message=str(err),
                )
            )
            return self._to_dto(failed_row), 200

        # 5. Transition state only if target_state differs from current state
        if command.target_state and command.target_state != context.current_state_name:
            self._state_service.transition_state(dto.device_id, command.target_state)

        success_row = self._log_repo.create(
            command_type=command.command_type,
            device_id=dto.device_id,
            payload=command.payload,
            status="success",
            error_message=None,
        )
        return self._to_dto(success_row), 200

    def list_commands(self, limit: int = 50) -> list[CommandLogDto]:
        rows = self._log_repo.list_recent(limit=limit)
        return [self._to_dto(r) for r in rows]