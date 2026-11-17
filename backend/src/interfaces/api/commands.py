from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from infrastructure.db import get_db
from application.commands.dto import CommandRequestDto, CommandLogDto
from application.commands.service import CommandService, DeviceNotActuatorError

router = APIRouter(prefix="/api/commands", tags=["commands"])


@router.post("", response_model=CommandLogDto)
def execute_command(
    dto: CommandRequestDto, response: Response, db: Session = Depends(get_db)
):
    service = CommandService(db)
    try:
        log_dto, http_code = service.submit_command(dto)
        response.status_code = http_code
        return log_dto
    except DeviceNotActuatorError as err:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(err))
    except ValueError as err:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(err))


@router.get("", response_model=list[CommandLogDto], status_code=status.HTTP_200_OK)
def get_command_history(
    limit: int = Query(50, ge=1, le=200), db: Session = Depends(get_db)
):
    service = CommandService(db)
    return service.list_commands(limit=limit)