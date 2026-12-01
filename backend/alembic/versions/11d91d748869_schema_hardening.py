"""schema_hardening

Revision ID: 11d91d748869
Revises: f6dfa5bdc327
Create Date: 2026-12-01 20:17:08.924853

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '11d91d748869'
down_revision: Union[str, Sequence[str], None] = 'f6dfa5bdc327'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_index(
        "ix_sensor_readings_device_recorded",
        "sensor_readings",
        ["device_id", "recorded_at"],
        if_not_exists=True,
    )
    op.create_index(
        "ix_alerts_status_created",
        "alerts",
        ["status", "created_at"],
        if_not_exists=True,
    )
    op.create_index(
        "ix_alerts_location_created",
        "alerts",
        ["location_id", "created_at"],
        if_not_exists=True,
    )
    op.create_index(
        "ix_command_log_created",
        "command_log",
        ["created_at"],
        if_not_exists=True,
    )


def downgrade() -> None:
    op.drop_index("ix_command_log_created", table_name="command_log", if_exists=True)
    op.drop_index("ix_alerts_location_created", table_name="alerts", if_exists=True)
    op.drop_index("ix_alerts_status_created", table_name="alerts", if_exists=True)
    op.drop_index("ix_sensor_readings_device_recorded", table_name="sensor_readings", if_exists=True)