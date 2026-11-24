from sqlalchemy.orm import Session
from domain.events.bus import EventBus
from domain.events.events import (
    ReadingCreated,
    ThresholdCrossed,
    CommandFailed,
    ActuatorStateChanged,
    AlertCreated,
)
from infrastructure.persistence.alert_repository import AlertRepository
from infrastructure.persistence.models import ZoneRow


class MoistureThresholdSubscriber:
    def __init__(self, db: Session, bus: EventBus) -> None:
        self._db = db
        self._bus = bus

    def on_reading(self, event: ReadingCreated) -> None:
        if event.unit != "vwc" or event.zone_id is None:
            return

        zone = self._db.query(ZoneRow).filter(ZoneRow.id == event.zone_id).first()
        if not zone:
            return

        if event.value < float(zone.moisture_threshold_low):
            self._bus.publish(
                ThresholdCrossed(
                    device_id=event.device_id,
                    location_id=event.location_id,
                    zone_id=event.zone_id,
                    moisture=event.value,
                    threshold_low=float(zone.moisture_threshold_low),
                )
            )


class AlertPersistenceSubscriber:
    def __init__(self, repo: AlertRepository, bus: EventBus) -> None:
        self._repo = repo
        self._bus = bus

    def _persist_and_announce(
        self,
        location_id,
        zone_id,
        device_id,
        severity: str,
        message: str,
        event_type: str,
    ) -> None:
        row = self._repo.create(
            location_id=location_id,
            zone_id=zone_id,
            device_id=device_id,
            severity=severity,
            message=message,
            event_type=event_type,
            status="active",
        )
        self._bus.publish(
            AlertCreated(
                alert_id=row.id,
                location_id=row.location_id,
                zone_id=row.zone_id,
                device_id=row.device_id,
                severity=row.severity,
                message=row.message,
                event_type=row.event_type,
                status=row.status,
                created_at=row.created_at,
            )
        )

    def on_threshold(self, event: ThresholdCrossed) -> None:
        self._persist_and_announce(
            location_id=event.location_id,
            zone_id=event.zone_id,
            device_id=event.device_id,
            severity="warning",
            message="Moisture below zone low",
            event_type="threshold.crossed",
        )

    def on_command(self, event: CommandFailed) -> None:
        self._persist_and_announce(
            location_id=event.location_id,
            zone_id=event.zone_id,
            device_id=event.device_id,
            severity="warning",
            message=event.message,
            event_type="command.failed",
        )

    def on_state(self, event: ActuatorStateChanged) -> None:
        if event.state != "error":
            return
        self._persist_and_announce(
            location_id=event.location_id,
            zone_id=event.zone_id,
            device_id=event.device_id,
            severity="critical",
            message="Actuator entered error",
            event_type="state.changed",
        )


def build_event_bus(db: Session) -> EventBus:
    bus = EventBus()
    alert_repo = AlertRepository(db)

    threshold_sub = MoistureThresholdSubscriber(db=db, bus=bus)
    persistence_sub = AlertPersistenceSubscriber(repo=alert_repo, bus=bus)

    bus.subscribe(ReadingCreated, threshold_sub.on_reading)
    bus.subscribe(ThresholdCrossed, persistence_sub.on_threshold)
    bus.subscribe(CommandFailed, persistence_sub.on_command)
    bus.subscribe(ActuatorStateChanged, persistence_sub.on_state)

    return bus