from uuid import UUID
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from application.devices.dto import DeviceDto, TransitionRequestDto
from application.devices.mappers import device_to_dto
from application.devices.family_service import DeviceFamilyService
from application.devices.state_service import ActuatorStateService
from application.readings.dto import ReadingDto
from application.readings.service import ReadingIngest
from domain.actuators.errors import IllegalTransitionError
from infrastructure.adapters.sensors.mqtt import MqttSensorAdapter
from infrastructure.db import get_db
from infrastructure.persistence.device_repository import DeviceRepository
from infrastructure.persistence.models import DeviceRow

router = APIRouter(prefix="/api/devices", tags=["devices"])


class DeviceReadingPayload(BaseModel):
    value: float
    unit: str


class SamplingResponseDto(BaseModel):
    sampling_interval_seconds: int
    tracking_enabled: bool


def get_device_service(db: Session = Depends(get_db)) -> DeviceFamilyService:
    repo = DeviceRepository(db)
    return DeviceFamilyService(repo)


@router.post(
    "/provision",
    status_code=status.HTTP_201_CREATED,
    response_model=list[DeviceDto],
)
def provision_family(
    family: Literal["simulation", "edge"] = Query(..., description="Device family to provision"),
    service: DeviceFamilyService = Depends(get_device_service),
):
    try:
        devices = service.provision_family(family)
        return [device_to_dto(d) for d in devices]
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err))


@router.get("", response_model=list[DeviceDto])
def list_devices(
    family: str | None = Query(None, alias="family"),
    role: str | None = Query(None, alias="role"),
    service: DeviceFamilyService = Depends(get_device_service),
):
    devices = service.list_devices(family=family, role=role)
    return [device_to_dto(d) for d in devices]


@router.post("/{device_id}/transition", status_code=status.HTTP_200_OK)
def transition_actuator_state(
    device_id: UUID, dto: TransitionRequestDto, db: Session = Depends(get_db)
):
    service = ActuatorStateService(db)
    try:
        context = service.transition_state(device_id, dto.target)
        return {
            "device_id": str(device_id),
            "state": context.current_state_name,
            "allowed_commands": context.allowed_commands,
        }
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(err))
    except IllegalTransitionError as err:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(err))


@router.get(
    "/{device_id}/sampling",
    response_model=SamplingResponseDto,
    status_code=status.HTTP_200_OK,
)
def get_device_sampling(device_id: UUID, db: Session = Depends(get_db)):
    device = db.query(DeviceRow).filter(DeviceRow.id == device_id).first()
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")
    return SamplingResponseDto(
        sampling_interval_seconds=device.sampling_interval_seconds,
        tracking_enabled=device.tracking_enabled,
    )


@router.post(
    "/{device_id}/readings",
    response_model=ReadingDto,
    status_code=status.HTTP_201_CREATED,
)
def post_device_reading(
    device_id: UUID, body: DeviceReadingPayload, db: Session = Depends(get_db)
):
    repo = DeviceRepository(db)
    device = repo.get_by_id(device_id)
    if not device:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Device not found")

    adapter = MqttSensorAdapter()
    reading = adapter.translate(device, body.model_dump(), source="http")
    ingest = ReadingIngest(db)
    return ingest.record(reading)