"""SQLAlchemy 2.0 ORM models for canonical security intelligence & provenance."""

from datetime import date, datetime
from typing import Any

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from vulngraph.db import Base

# Uses native fast JSONB on PostgreSQL, falls back to standard JSON elsewhere (e.g. SQLite tests).
JSONPayload = JSON().with_variant(JSONB(), "postgresql")


class DataVersion(Base):
    """Tracks every ingestion snapshot for reproducibility, caching, and rollback."""

    __tablename__ = "data_versions"

    data_version: Mapped[str] = mapped_column(String(64), primary_key=True)
    source: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="running")
    record_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Vulnerability(Base):
    """Canonical merged vulnerability record (shared public intelligence scope)."""

    __tablename__ = "vulnerabilities"

    vuln_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    cvss_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    cvss_vector: Mapped[str | None] = mapped_column(String(128), nullable=True)
    epss_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    epss_percentile: Mapped[float | None] = mapped_column(Float, nullable=True)
    in_kev: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    kev_date_added: Mapped[date | None] = mapped_column(Date, nullable=True)
    exploit_maturity: Mapped[str | None] = mapped_column(String(32), nullable=True)
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    modified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    data_version: Mapped[str] = mapped_column(
        ForeignKey("data_versions.data_version"), nullable=False, index=True
    )


class VulnerabilityAlias(Base):
    """Maps alternate identifiers (CVE, GHSA, PYSEC, OSV) to one canonical vuln_id."""

    __tablename__ = "vulnerability_aliases"
    __table_args__ = (UniqueConstraint("alias_scheme", "alias_id", name="uq_alias_scheme_id"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    vuln_id: Mapped[str] = mapped_column(
        ForeignKey("vulnerabilities.vuln_id", ondelete="CASCADE"), nullable=False, index=True
    )
    alias_scheme: Mapped[str] = mapped_column(String(32), nullable=False)
    alias_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    source: Mapped[str] = mapped_column(String(32), nullable=False)


class SourceObservation(Base):
    """Preserves each authoritative source's raw observation for conflicts & replay."""

    __tablename__ = "source_observations"
    __table_args__ = (
        Index("ix_obs_vuln_source", "vuln_id", "source"),
        UniqueConstraint("source", "source_record_id", "raw_record_hash", name="uq_obs_dedup"),
    )

    observation_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    vuln_id: Mapped[str] = mapped_column(
        ForeignKey("vulnerabilities.vuln_id", ondelete="CASCADE"), nullable=False
    )
    source: Mapped[str] = mapped_column(String(32), nullable=False)
    source_record_id: Mapped[str] = mapped_column(String(64), nullable=False)
    raw_record_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    raw_s3_uri: Mapped[str | None] = mapped_column(String(512), nullable=True)
    observed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    source_modified_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    data_version: Mapped[str] = mapped_column(
        ForeignKey("data_versions.data_version"), nullable=False
    )


class PackageAffectedRange(Base):
    """Ecosystem-aware affected version ranges plus faithful original source JSON."""

    __tablename__ = "package_affected_ranges"
    __table_args__ = (Index("ix_pkg_range_lookup", "ecosystem", "package_name"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    vuln_id: Mapped[str] = mapped_column(
        ForeignKey("vulnerabilities.vuln_id", ondelete="CASCADE"), nullable=False, index=True
    )
    advisory_id: Mapped[str] = mapped_column(String(64), nullable=False)
    source: Mapped[str] = mapped_column(String(32), nullable=False)
    ecosystem: Mapped[str] = mapped_column(String(32), nullable=False)
    package_name: Mapped[str] = mapped_column(String(255), nullable=False)
    range_type: Mapped[str] = mapped_column(String(32), nullable=False)
    introduced_version: Mapped[str | None] = mapped_column(String(128), nullable=True)
    fixed_version: Mapped[str | None] = mapped_column(String(128), nullable=True)
    last_affected_version: Mapped[str | None] = mapped_column(String(128), nullable=True)
    raw_ranges_json: Mapped[dict[str, Any] | list[Any]] = mapped_column(JSONPayload, nullable=False)
