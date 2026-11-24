from uuid import UUID
from sqlalchemy.orm import Session

from domain.actuators.context import ActuatorContext
from domain.events.bus import EventBus
from domain.events.events import ActuatorStateChanged
from application.alerts.subscribers import build_event_bus
from infrastructure.persistence.actuator_state_repository import ActuatorStateRepository
from infrastructure.persistence.models import DeviceRow


class ActuatorStateService:
    def __init__(self, db: Session, bus: EventBus | None = None) -> None:
        self._db = db
        self._bus = bus or build_event_bus(db)
        self._repo = ActuatorStateRepository(db)

    def get_context(self, device_id: UUID) -> ActuatorContext:
        current_state = self._repo.get_state(device_id)
        return ActuatorContext.create(device_id, current_state)

    def transition_state(self, device_id: UUID, target_state: str) -> ActuatorContext:
        context = self.get_context(device_id)
        context.transition(target_state)
        self._repo.save_state(device_id, context.current_state_name)

        device = self._db.query(DeviceRow).filter(DeviceRow.id == device_id).first()
        self._bus.publish(
            ActuatorStateChanged(
                device_id=device_id,
                location_id=device.location_id if device else None,
                zone_id=device.zone_id if device else None,
                state=context.current_state_name,
            )
        )
        return context