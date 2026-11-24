from datetime import datetime
from uuid import UUID
from sqlalchemy.orm import Session
from infrastructure.persistence.models import AlertRow


class AlertRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def create(
        self,
        location_id: UUID | None,
        zone_id: UUID | None,
        device_id: UUID | None,
        severity: str,
        message: str,
        event_type: str,
        status: str = "active",
    ) -> AlertRow:
        row = AlertRow(
            location_id=location_id,
            zone_id=zone_id,
            device_id=device_id,
            severity=severity,
            message=message,
            event_type=event_type,
            status=status,
        )
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return row

    def list_alerts(
        self,
        status: str = "active",
        location_id: UUID | None = None,
        zone_id: UUID | None = None,
        since: datetime | None = None,
        limit: int = 50,
    ) -> list[AlertRow]:
        query = self._db.query(AlertRow)

        if status != "all":
            query = query.filter(AlertRow.status == status)
        if location_id is not None:
            query = query.filter(AlertRow.location_id == location_id)
        if zone_id is not None:
            query = query.filter(AlertRow.zone_id == zone_id)
        if since is not None:
            query = query.filter(AlertRow.created_at >= since)

        return query.order_by(AlertRow.created_at.desc()).limit(limit).all()