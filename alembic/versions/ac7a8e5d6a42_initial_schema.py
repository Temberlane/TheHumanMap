"""Initial schema

Revision ID: ac7a8e5d6a42
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from geoalchemy2 import Geography
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "ac7a8e5d6a42"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Enable PostGIS extension
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis;")

    # Create places table
    op.create_table(
        "places",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column(
            "type",
            sa.Enum(
                "shelter",
                "washroom",
                "shower",
                "drop_in",
                "food",
                "other",
                name="placetype",
            ),
            nullable=False,
        ),
        sa.Column("latitude", sa.Float(), nullable=False),
        sa.Column("longitude", sa.Float(), nullable=False),
        sa.Column(
            "geom",
            Geography(geometry_type="POINT", srid=4326),
            nullable=False,
        ),
        sa.Column("address", sa.String(255)),
        sa.Column("city", sa.String(100), server_default="Ottawa"),
        sa.Column("province", sa.String(50), server_default="ON"),
        sa.Column("postal_code", sa.String(10)),
        sa.Column("eligibility_tags", postgresql.ARRAY(sa.String()), server_default="{}"),
        sa.Column("notes", sa.Text()),
        sa.Column("source", sa.String(255)),
        sa.Column("verified_at", sa.DateTime(timezone=True)),
        sa.Column("verified_by", sa.String(100)),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.func.now(),
        ),
    )

    # Create spatial index on places.geom
    op.execute(
        "CREATE INDEX idx_places_geom ON places USING GIST (geom);"
    )

    # Create hours table
    op.create_table(
        "hours",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "place_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("places.id"),
            nullable=False,
        ),
        sa.Column("day_of_week", sa.String(20), nullable=False),
        sa.Column("open_time", sa.Time(), nullable=False),
        sa.Column("close_time", sa.Time(), nullable=False),
    )

    # Create hour_exceptions table
    op.create_table(
        "hour_exceptions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "place_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("places.id"),
            nullable=False,
        ),
        sa.Column("date", sa.Date(), nullable=False),
        sa.Column("open_time", sa.Time(), nullable=True),
        sa.Column("close_time", sa.Time(), nullable=True),
        sa.Column("note", sa.String(255)),
    )

    # Create capacities table
    op.create_table(
        "capacities",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "place_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("places.id"),
            nullable=False,
        ),
        sa.Column("metric", sa.String(50), nullable=False),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("until", sa.DateTime(timezone=True)),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_by", sa.String(100)),
    )

    # Create verifications table
    op.create_table(
        "verifications",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column(
            "place_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("places.id"),
            nullable=False,
        ),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("verified_by", sa.String(100), nullable=False),
        sa.Column("notes", sa.Text()),
        sa.Column("source", sa.String(255)),
    )

    # Create indexes
    op.create_index("idx_places_type", "places", ["type"])
    op.create_index("idx_places_city", "places", ["city"])
    op.create_index("idx_hours_place_id", "hours", ["place_id"])
    op.create_index("idx_hour_exceptions_place_id", "hour_exceptions", ["place_id"])
    op.create_index("idx_hour_exceptions_date", "hour_exceptions", ["date"])
    op.create_index("idx_capacities_place_id", "capacities", ["place_id"])
    op.create_index("idx_verifications_place_id", "verifications", ["place_id"])


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_table("verifications")
    op.drop_table("capacities")
    op.drop_table("hour_exceptions")
    op.drop_table("hours")
    op.drop_table("places")

    # Drop PostGIS extension
    op.execute("DROP EXTENSION IF EXISTS postgis;")
