from uuid import UUID
from sqlalchemy.orm import Session
from infrastructure.persistence.models import CommandLogRow


class CommandLogRepository:
    def __init__(self, db: Session) -> None:
        self._db = db

    def create(
        self,
        command_type: str,
        device_id: UUID,
        payload: dict,
        status: str,
        error_message: str | None = None,
    ) -> CommandLogRow:
        row = CommandLogRow(
            command_type=command_type,
            device_id=device_id,
            payload=payload,
            status=status,
            error_message=error_message,
        )
        self._db.add(row)
        self._db.commit()
        self._db.refresh(row)
        return row

    def list_recent(self, limit: int = 50) -> list[CommandLogRow]:
        return (
            self._db.query(CommandLogRow)
            .order_by(CommandLogRow.created_at.desc())
            .limit(limit)
            .all()
        )