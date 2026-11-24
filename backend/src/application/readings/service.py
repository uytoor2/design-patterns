from uuid import UUID
from sqlalchemy.orm import Session

from domain.devices.entity import Device
from domain.events.bus import EventBus
from domain.events.events import ReadingCreated
from domain.sensors.reading import Reading
from application.alerts.subscribers import build_event_bus
from application.readings.dto import ReadingDto
from infrastructure.adapters.sensors.factory import get_sensor_adapter
from infrastructure.persistence.models import DeviceRow
from infrastructure.persistence.reading_repository import ReadingRepository


class ReadingIngest:
    def __init__(self, db: Session, bus: EventBus | None = None) -> None:
        self._db = db
        self._repo = ReadingRepository(db)
        self._bus = bus or build_event_bus(db)

    def _publish_if_tracked(self, dev_row: DeviceRow | None, row) -> None:
        if dev_row and dev_row.tracking_enabled:
            self._bus.publish(
                ReadingCreated(
                    device_id=dev_row.id,
                    location_id=dev_row.location_id,
                    zone_id=dev_row.zone_id,
                    value=float(row.value),
                    unit=row.unit,
                    source=row.source,
                    recorded_at=row.recorded_at,
                )
            )

    def take_reading(self, device_id: UUID) -> ReadingDto:
        dev_row = self._db.query(DeviceRow).filter(DeviceRow.id == device_id).first()
        if not dev_row:
            raise ValueError(f"Device {device_id} not found")

        domain_device = Device(
            id=dev_row.id,
            device_type=dev_row.device_type,
            role=dev_row.role,
            device_family=dev_row.device_family,
            display_name=dev_row.display_name or "",
            default_config=dev_row.default_config,
        )

        adapter = get_sensor_adapter(domain_device)
        reading = adapter.read(domain_device)
        row = self._repo.insert(reading)

        self._publish_if_tracked(dev_row, row)

        return ReadingDto(
            device_id=row.device_id,
            value=float(row.value),
            unit=row.unit,
            source=row.source,
            recorded_at=row.recorded_at,
        )

    def record(self, reading: Reading) -> ReadingDto:
        row = self._repo.insert(reading)
        dev_row = self._db.query(DeviceRow).filter(DeviceRow.id == reading.device_id).first()

        self._publish_if_tracked(dev_row, row)

        return ReadingDto(
            device_id=row.device_id,
            value=float(row.value),
            unit=row.unit,
            source=row.source,
            recorded_at=row.recorded_at,
        )