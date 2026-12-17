from pydantic import BaseModel, HttpUrl, Field
from typing import Optional, List, Any

class ScanRequest(BaseModel):
    url: HttpUrl
    max_pages: int = Field(default=5, ge=1, le=5)

class IssueOut(BaseModel):
    id: int
    rule_id: str
    impact: Optional[str]
    category: Optional[str]
    title: str
    description: Optional[str]
    help_text: Optional[str]
    help_url: Optional[str]
    wcag_tags: list[str] = []
    page_url: Optional[str]
    affected_count: int
    nodes: list[Any] = []
    model_config = {"from_attributes": True}

class ScanOut(BaseModel):
    id: int
    url: str
    status: str
    score: float
    total_violations: int
    pages_scanned: int
    created_at: Any
    model_config = {"from_attributes": True}
