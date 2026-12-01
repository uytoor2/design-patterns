import json
import logging
import os
from uuid import UUID
from infrastructure.db import SessionLocal
from infrastructure.persistence.models import DeviceRow
from infrastructure.adapters.sensors.translator import translate_payload
from application.readings.service import ReadingIngest

logger = logging.getLogger(__name__)


def handle_mqtt_reading(topic: str, payload_bytes: bytes) -> None:
    # Topic format: greenhouse/devices/{device_id}/reading
    parts = topic.split("/")
    if len(parts) != 4 or parts[0] != "greenhouse" or parts[1] != "devices" or parts[3] != "reading":
        return

    try:
        device_id = UUID(parts[2])
        data = json.loads(payload_bytes.decode("utf-8"))
    except Exception:
        logger.warning("Invalid MQTT topic or JSON payload: %s", topic)
        return

    db = SessionLocal()
    try:
        device = db.query(DeviceRow).filter(DeviceRow.id == device_id).first()
        if not device:
            logger.warning("Unknown device_id in MQTT reading: %s", device_id)
            return

        reading = translate_payload(device_id, data, source="mqtt")
        ReadingIngest(db).record(reading)
    finally:
        db.close()