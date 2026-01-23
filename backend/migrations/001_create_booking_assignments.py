"""
Migration script to create booking_assignments table
"""

from sqlmodel import Session, SQLModel, create_engine
from alembic import op
import sqlalchemy as sa
import uuid
from datetime import datetime
from enum import Enum

def upgrade():
    # Create the booking_assignments table
    op.create_table(
        'booking_assignments',
        sa.Column('id', sa.Uuid, primary_key=True, default=uuid.uuid4),
        sa.Column('booking_id', sa.Uuid, sa.ForeignKey('bookings.id'), nullable=False, index=True),
        sa.Column('washer_id', sa.Uuid, sa.ForeignKey('users.id'), nullable=False, index=True),
        sa.Column('status', sa.String, default='CONFIRMED', nullable=False),
        sa.Column('assigned_at', sa.DateTime, default=datetime.utcnow, nullable=False),
        sa.Column('created_at', sa.DateTime, default=datetime.utcnow, nullable=False),
        sa.Column('updated_at', sa.DateTime, default=datetime.utcnow, nullable=False),
    )

    # Create indexes
    op.create_index('idx_booking_assignments_booking_id', 'booking_assignments', ['booking_id'])
    op.create_index('idx_booking_assignments_washer_id', 'booking_assignments', ['washer_id'])


def downgrade():
    # Drop the booking_assignments table
    op.drop_table('booking_assignments')