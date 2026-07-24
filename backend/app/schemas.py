"""Pydantic schemas for request/response validation."""
from __future__ import annotations

from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field


# ---- Auth ----
class UserRegister(BaseModel):
    email: EmailStr
    password: str = Field(..., min_length=6, max_length=128)
    name: str = Field("", max_length=100)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    name: str
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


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
    delivered: bool = False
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
    sentiment: Optional[str] = None
    intent: Optional[str] = None
    ai_summary: Optional[str] = None
    thread_id: Optional[str] = None
    entities: Optional[dict] = None
    priority_score: int = 50
    auto_drafted_at: Optional[datetime] = None
    received_at: datetime
    responded_at: Optional[datetime] = None
    ai_used: bool
    is_archived: bool = False
    snoozed_until: Optional[datetime] = None
    assigned_to: Optional[int] = None
    mail_account_id: Optional[int] = None
    user_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime
    replies: List[ReplyOut] = []
    follow_ups: List[FollowUpOut] = []
    notes: List["EmailNoteOut"] = []


class EmailListItem(BaseModel):
    """Lighter email shape for list view (no body / replies)."""
    model_config = ConfigDict(from_attributes=True)
    id: int
    sender: str
    subject: Optional[str] = None
    category: Optional[CategoryOut] = None
    urgency: str
    status: str
    sentiment: Optional[str] = None
    intent: Optional[str] = None
    ai_summary: Optional[str] = None
    thread_id: Optional[str] = None
    received_at: datetime
    responded_at: Optional[datetime] = None
    ai_used: bool
    has_replies: bool = False
    is_archived: bool = False
    snoozed_until: Optional[datetime] = None
    assigned_to: Optional[int] = None
    priority_score: int = 50
    auto_drafted_at: Optional[datetime] = None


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
    sentiment: Optional[str] = None
    intent: Optional[str] = None
    ai_summary: Optional[str] = None
    priority_score: int = 50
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
    delivered: bool = False
    delivery_method: str = "marked"  # "smtp" or "marked"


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


# ---- Settings ----
class UserSettingsOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    default_tone: str
    auto_analyze: bool
    theme: str = "light"
    updated_at: datetime


class UserSettingsUpdate(BaseModel):
    default_tone: Optional[str] = None
    auto_analyze: Optional[bool] = None
    theme: Optional[str] = None


class ConnectionStatus(BaseModel):
    imap: dict
    smtp: dict
    ai: dict


# ---- Reply send (with optional edited body) ----
class ReplySendRequest(BaseModel):
    body: Optional[str] = None  # if provided, overrides the stored draft body


class ReplyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email_id: int
    body: str
    tone: str
    used: bool
    sent_at: Optional[datetime] = None
    delivered: bool = False
    ai_used: bool
    is_scheduled: bool = False
    is_auto_draft: bool = False
    coach_score: Optional[dict] = None
    scheduled_at: Optional[datetime] = None
    created_at: datetime


# ============================================================================
# NEW SCHEMAS — Major Feature Expansion
# ============================================================================

# ---- Templates ----
class TemplateCreate(BaseModel):
    name: str = Field(..., max_length=100)
    subject: Optional[str] = None
    body: str = Field(..., min_length=1)
    category_id: Optional[int] = None
    tone: str = "professional"


class TemplateUpdate(BaseModel):
    name: Optional[str] = None
    subject: Optional[str] = None
    body: Optional[str] = None
    category_id: Optional[int] = None
    tone: Optional[str] = None


class TemplateOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    subject: Optional[str] = None
    body: str
    category_id: Optional[int] = None
    category: Optional[CategoryOut] = None
    tone: str
    created_at: datetime
    updated_at: datetime


# ---- Mail Accounts ----
class MailAccountCreate(BaseModel):
    email_address: EmailStr
    imap_host: str
    imap_port: int = 993
    imap_password: str = ""
    smtp_host: Optional[str] = None
    smtp_port: int = 587
    smtp_password: Optional[str] = None
    is_active: bool = True


class MailAccountUpdate(BaseModel):
    email_address: Optional[EmailStr] = None
    imap_host: Optional[str] = None
    imap_port: Optional[int] = None
    imap_password: Optional[str] = None
    smtp_host: Optional[str] = None
    smtp_port: Optional[int] = None
    smtp_password: Optional[str] = None
    is_active: Optional[bool] = None


class MailAccountOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email_address: str
    imap_host: str
    imap_port: int
    smtp_host: Optional[str] = None
    smtp_port: int
    is_active: bool
    last_synced_at: Optional[datetime] = None
    created_at: datetime


# ---- Automation Rules ----
class AutomationRuleCreate(BaseModel):
    name: str = Field(..., max_length=100)
    conditions: dict
    actions: dict
    is_active: bool = True
    priority: int = 0


class AutomationRuleUpdate(BaseModel):
    name: Optional[str] = None
    conditions: Optional[dict] = None
    actions: Optional[dict] = None
    is_active: Optional[bool] = None
    priority: Optional[int] = None


class AutomationRuleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    conditions: dict
    actions: dict
    is_active: bool
    priority: int
    created_at: datetime
    updated_at: datetime


# ---- Contacts ----
class ContactCreate(BaseModel):
    email: EmailStr
    name: Optional[str] = None
    company: Optional[str] = None
    phone: Optional[str] = None
    notes: Optional[str] = None


class ContactUpdate(BaseModel):
    email: Optional[EmailStr] = None
    name: Optional[str] = None
    company: Optional[str] = None
    phone: Optional[str] = None
    notes: Optional[str] = None


class ContactOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    name: Optional[str] = None
    company: Optional[str] = None
    phone: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime
    updated_at: datetime


# ---- Email Notes ----
class EmailNoteCreate(BaseModel):
    body: str = Field(..., min_length=1)


class EmailNoteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email_id: int
    user_id: int
    body: str
    created_at: datetime


# ---- Notifications ----
class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    type: str
    title: str
    message: str
    related_email_id: Optional[int] = None
    is_read: bool
    created_at: datetime


class NotificationCountResponse(BaseModel):
    unread: int
    total: int


# ---- Webhooks ----
class WebhookCreate(BaseModel):
    url: str = Field(..., max_length=500)
    events: List[str] = []
    is_active: bool = True
    secret: Optional[str] = None


class WebhookUpdate(BaseModel):
    url: Optional[str] = None
    events: Optional[List[str]] = None
    is_active: Optional[bool] = None
    secret: Optional[str] = None


class WebhookOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    url: str
    events: list
    is_active: bool
    secret: Optional[str] = None
    created_at: datetime


# ---- Bulk Actions ----
class BulkActionRequest(BaseModel):
    email_ids: List[int] = Field(..., min_length=1)
    action: str  # archive, unarchive, snooze, unsnooze, categorize, urgency, assign, status, delete
    value: Optional[str] = None
    hours: Optional[int] = None


class BulkActionResponse(BaseModel):
    action: str
    affected: int
    message: str


# ---- Snooze ----
class SnoozeRequest(BaseModel):
    hours: int = Field(..., ge=1, le=720)  # max 30 days


# ---- Scheduled Reply ----
class ScheduleReplyRequest(BaseModel):
    scheduled_at: datetime
    body: Optional[str] = None


# ---- Analytics enhancement ----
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
    by_sentiment: dict = {}
    volume_trend: List[dict]
    response_time_trend: List[dict]


# ---- Email assignment ----
class AssignRequest(BaseModel):
    user_id: Optional[int] = None  # None to unassign


# ============================================================================
# COMPETITIVE EDGE SCHEMAS
# ============================================================================

# ---- AI Summary ----
class SummarizeResponse(BaseModel):
    email_id: int
    summary: str
    ai_used: bool


# ---- Undo Send ----
class UndoSendResponse(BaseModel):
    reply_id: int
    undone: bool
    message: str


# ---- Read Receipt Tracking ----
class SentTrackingOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    reply_id: Optional[int] = None
    recipient: str
    subject: Optional[str] = None
    tracking_id: str
    sent_at: datetime
    is_undone: bool = False
    opened_at: Optional[datetime] = None
    open_count: int = 0


# ---- Command Palette search ----
class CommandSearchResponse(BaseModel):
    emails: List[EmailListItem] = []
    templates: List[dict] = []
    contacts: List[dict] = []


# ============================================================================
# WORLD-CLASS FEATURE SCHEMAS
# ============================================================================

# ---- Ghostwriter ----
class GhostwriteRequest(BaseModel):
    tone: str = "professional"


class GhostwriteResponse(BaseModel):
    email_id: int
    reply_body: str
    voice_matched: bool


class VoiceProfileResponse(BaseModel):
    voice_profile: Optional[dict] = None
    updated_at: Optional[datetime] = None
    sample_count: int = 0


# ---- Email Coach ----
class CoachScoreResponse(BaseModel):
    overall: int
    tone_score: int
    clarity_score: int
    length_score: int
    persuasiveness_score: int
    suggestions: List[str] = []


# ---- Priority Score ----
class PriorityScoreResponse(BaseModel):
    email_id: int
    score: int
    reason: str


# ---- Conversational Chat ----
class ChatRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)


class ChatResponse(BaseModel):
    answer: str
    related_email_ids: List[int] = []


# ---- Snippets ----
class SnippetCreate(BaseModel):
    shortcut: str = Field(..., max_length=50)
    title: str = Field(..., max_length=100)
    body: str = Field(..., min_length=1)
    category: Optional[str] = None


class SnippetUpdate(BaseModel):
    shortcut: Optional[str] = None
    title: Optional[str] = None
    body: Optional[str] = None
    category: Optional[str] = None


class SnippetOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    shortcut: str
    title: str
    body: str
    category: Optional[str] = None
    times_used: int = 0
    created_at: datetime
    updated_at: datetime


class SnippetUseRequest(BaseModel):
    context: dict = {}


# ---- Email Sequences ----
class SequenceStepCreate(BaseModel):
    step_order: int = 0
    subject: Optional[str] = None
    body: str = Field(..., min_length=1)
    delay_hours: int = Field(24, ge=0, le=720)
    tone: str = "professional"


class SequenceStepOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    step_order: int
    subject: Optional[str] = None
    body: str
    delay_hours: int
    tone: str
    created_at: datetime


class SequenceCreate(BaseModel):
    name: str = Field(..., max_length=150)
    description: Optional[str] = None
    trigger: str = "manual"
    trigger_config: Optional[dict] = None
    stop_on_reply: bool = True
    is_active: bool = True
    steps: List[SequenceStepCreate] = []


class SequenceUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    trigger: Optional[str] = None
    trigger_config: Optional[dict] = None
    stop_on_reply: Optional[bool] = None
    is_active: Optional[bool] = None
    steps: Optional[List[SequenceStepCreate]] = None


class SequenceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: Optional[str] = None
    trigger: str
    trigger_config: Optional[dict] = None
    stop_on_reply: bool
    is_active: bool
    steps: List[SequenceStepOut] = []
    created_at: datetime
    updated_at: datetime


class SequenceEnrollRequest(BaseModel):
    contact_email: EmailStr
    contact_name: Optional[str] = None


class SequenceEnrollmentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    sequence_id: int
    contact_email: str
    contact_name: Optional[str] = None
    current_step: int
    status: str
    enrolled_at: datetime
    next_step_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None


# ---- Velocity Metrics ----
class VelocityResponse(BaseModel):
    processed_today: int
    processed_this_week: int
    avg_response_minutes: Optional[float] = None
    pending_count: int
    inbox_zero: bool
    ai_replies_used: int
    auto_drafts_generated: int
    priority_buckets: dict
    streak_days: int
    time_saved_minutes: int
