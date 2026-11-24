from dataclasses import dataclass
from datetime import datetime
from uuid import UUID


@dataclass(frozen=True)
class ReadingCreated:
    device_id: UUID | None
    location_id: UUID | None
    zone_id: UUID | None
    value: float
    unit: str
    source: str
    recorded_at: datetime


@dataclass(frozen=True)
class ThresholdCrossed:
    device_id: UUID | None
    location_id: UUID | None
    zone_id: UUID | None
    moisture: float
    threshold_low: float


@dataclass(frozen=True)
class CommandFailed:
    device_id: UUID | None
    location_id: UUID | None
    zone_id: UUID | None
    command_type: str
    message: str


@dataclass(frozen=True)
class ActuatorStateChanged:
    device_id: UUID | None
    location_id: UUID | None
    zone_id: UUID | None
    state: str


@dataclass(frozen=True)
class AlertCreated:
    alert_id: UUID
    location_id: UUID | None
    zone_id: UUID | None
    device_id: UUID | None
    severity: str
    message: str
    event_type: str
    status: str
    created_at: datetime