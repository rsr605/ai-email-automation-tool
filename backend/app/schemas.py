"""Pydantic schemas for request/response validation."""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---- Category ----
class CategoryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    label: str
    description: Optional[str] = None


# ---- Email ----
class EmailCreate(BaseModel):
    sender: EmailStr
    recipient: Optional[EmailStr] = None
    subject: Optional[str] = None
    body: str = Field(..., min_length=1)
    message_id: Optional[str] = None
    received_at: Optional[datetime] = None


class ReplyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email_id: int
    body: str
    tone: str
    used: bool
    sent_at: Optional[datetime] = None
    ai_used: bool
    created_at: datetime


class FollowUpOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email_id: int
    due_at: datetime
    status: str
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class EmailOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    message_id: Optional[str] = None
    sender: str
    recipient: Optional[str] = None
    subject: Optional[str] = None
    body: str
    category: Optional[CategoryOut] = None
    urgency: str
    status: str
    entities: Optional[dict] = None
    received_at: datetime
    responded_at: Optional[datetime] = None
    ai_used: bool
    created_at: datetime
    updated_at: datetime
    replies: List[ReplyOut] = []
    follow_ups: List[FollowUpOut] = []


class EmailListItem(BaseModel):
    """Lighter email shape for list view (no body / replies)."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    sender: str
    subject: Optional[str] = None
    category: Optional[CategoryOut] = None
    urgency: str
    status: str
    received_at: datetime
    responded_at: Optional[datetime] = None
    ai_used: bool
    has_replies: bool = False


class EmailListResponse(BaseModel):
    items: List[EmailListItem]
    total: int
    page: int
    size: int


# ---- AI Search ----
class SearchRequest(BaseModel):
    query: str = Field(..., min_length=0)
    limit: int = Field(20, ge=1, le=50)


class SearchResponse(BaseModel):
    items: List[EmailListItem]
    total: int
    ai_used: bool
    parsed_filters: dict
    query: str
    suggestions: List[str] = []


class AnalyzeResponse(BaseModel):
    email_id: int
    category: Optional[CategoryOut] = None
    urgency: str
    entities: Optional[dict] = None
    ai_used: bool
    replies_created: int


# ---- Replies ----
class ReplyCreate(BaseModel):
    body: str
    tone: str = "professional"


class ReplySendResponse(BaseModel):
    id: int
    email_id: int
    used: bool
    sent_at: datetime
    email_status: str


# ---- Follow-ups ----
class FollowUpUpdate(BaseModel):
    status: str
    notes: Optional[str] = None


class FollowUpCreate(BaseModel):
    email_id: int
    due_at: datetime
    notes: Optional[str] = None


# ---- Analytics ----
class AnalyticsResponse(BaseModel):
    total_emails: int
    responded_count: int
    pending_count: int
    average_response_hours: Optional[float] = None
    median_response_hours: Optional[float] = None
    p90_response_hours: Optional[float] = None
    resolution_rate: float
    by_category: dict
    by_urgency: dict
    by_status: dict
    volume_trend: List[dict]
    response_time_trend: List[dict]


# ---- Generic ----
class MessageResponse(BaseModel):
    message: str
    detail: Optional[dict] = None


# ---- IMAP ----
class ImapStatusResponse(BaseModel):
    enabled: bool
    host: Optional[str] = None
    user: Optional[str] = None


class ImapFetchResponse(BaseModel):
    fetched: int
    deduped: int
    message: str
