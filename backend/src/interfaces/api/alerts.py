from datetime import datetime
from typing import Literal
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from infrastructure.db import get_db
from infrastructure.persistence.alert_repository import AlertRepository
from application.alerts.dto import AlertDto

router = APIRouter(prefix="/api/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertDto], status_code=status.HTTP_200_OK)
def get_alerts(
    status_filter: str = Query("active", alias="status"),
    location_id: UUID | None = Query(None),
    zone_id: UUID | None = Query(None),
    since: datetime | None = Query(None),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    if status_filter not in {"active", "resolved", "all"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid status. Allowed values: active, resolved, all.",
        )

    repo = AlertRepository(db)
    rows = repo.list_alerts(
        status=status_filter,
        location_id=location_id,
        zone_id=zone_id,
        since=since,
        limit=limit,
    )
    return [
        AlertDto(
            id=r.id,
            location_id=r.location_id,
            zone_id=r.zone_id,
            device_id=r.device_id,
            severity=r.severity,
            message=r.message,
            event_type=r.event_type,
            status=r.status,
            created_at=r.created_at,
        )
        for r in rows
    ]