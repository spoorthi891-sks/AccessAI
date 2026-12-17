from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from .database import Base

class Scan(Base):
    __tablename__ = "scans"
    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, nullable=False, index=True)
    status = Column(String, default="completed", nullable=False)
    score = Column(Float, default=0)
    total_violations = Column(Integer, default=0)
    pages_scanned = Column(Integer, default=0)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    issues = relationship("Issue", back_populates="scan", cascade="all, delete-orphan")

class Issue(Base):
    __tablename__ = "issues"
    id = Column(Integer, primary_key=True, index=True)
    scan_id = Column(Integer, ForeignKey("scans.id", ondelete="CASCADE"), nullable=False)
    rule_id = Column(String, nullable=False)
    impact = Column(String)
    category = Column(String)
    title = Column(String)
    description = Column(Text)
    help_text = Column(Text)
    help_url = Column(String)
    wcag_tags = Column(JSON, default=list)
    page_url = Column(String)
    affected_count = Column(Integer, default=0)
    nodes = Column(JSON, default=list)
    scan = relationship("Scan", back_populates="issues")
