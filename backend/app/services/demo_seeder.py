"""Demo inbox seeder — seeds realistic emails across categories on first boot."""
from __future__ import annotations

import logging
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Email

logger = logging.getLogger("app.services.demo_seeder")

# Realistic demo emails spanning categories and urgencies.
DEMO_EMAILS = [
    {
        "sender": "Sarah Chen <sarah.chen@acmecorp.com>",
        "recipient": "you@yourcompany.com",
        "subject": "Q3 Budget Review — need your input by Friday",
        "body": (
            "Hi,\n\n"
            "I'm putting together the Q3 budget review for the engineering org. "
            "Could you send me your team's projected headcount and tooling spend by end of day Friday? "
            "This is important — leadership is meeting Monday morning and I need the numbers beforehand.\n\n"
            "Let me know if you have questions.\n\n"
            "Thanks,\n"
            "Sarah Chen\n"
            "Director of Engineering, Acme Corp"
        ),
        "received_at_offset_hours": 2,
        "message_id": "demo-001@acmecorp.com",
    },
    {
        "sender": "billing@cloudprovider.io",
        "recipient": "you@yourcompany.com",
        "subject": "Invoice #INV-2026-0492 — $1,240.00",
        "body": (
            "Your monthly cloud subscription has been charged.\n\n"
            "Invoice #INV-2026-0492\n"
            "Amount: $1,240.00 USD\n"
            "Billing period: 2026-06-19 to 2026-07-19\n"
            "Payment method: Visa ending 4242\n\n"
            "View your invoice at https://billing.cloudprovider.io/invoices/492\n\n"
            "Thank you for your business."
        ),
        "received_at_offset_hours": 5,
        "message_id": "demo-002@cloudprovider.io",
    },
    {
        "sender": "frustrated.user@gmail.com",
        "recipient": "support@yourcompany.com",
        "subject": "URGENT: Cannot log in to my account — production down",
        "body": (
            "I've been trying to log in for the past hour and I keep getting a 500 error. "
            "This is urgent — I have a client demo in 30 minutes and I need access immediately. "
            "I've already tried resetting my password twice and nothing works. "
            "Please help ASAP, this is critical for my business."
        ),
        "received_at_offset_hours": 0.5,
        "message_id": "demo-003@gmail.com",
    },
    {
        "sender": "noreply@newsletters.daily",
        "recipient": "you@yourcompany.com",
        "subject": "🔥 50% OFF — Today only! Don't miss our biggest sale",
        "body": (
            "BIGGEST SALE OF THE YEAR!\n\n"
            "Get 50% off all annual plans today only. Use code SAVE50 at checkout.\n\n"
            "Don't miss out — this offer expires at midnight.\n\n"
            "Click here to shop now. Unsubscribe anytime."
        ),
        "received_at_offset_hours": 18,
        "message_id": "demo-004@newsletters.daily",
    },
    {
        "sender": "security@yourbank.com",
        "recipient": "you@yourcompany.com",
        "subject": "Action required: suspicious login attempt on your account",
        "body": (
            "We detected a suspicious login attempt on your account from an unrecognized device.\n\n"
            "Location: Moscow, Russia\n"
            "Time: 2026-07-19 03:14 UTC\n"
            "IP: 185.220.101.45\n\n"
            "If this was not you, please verify your identity and reset your password immediately.\n\n"
            "Click here to secure your account."
        ),
        "received_at_offset_hours": 1,
        "message_id": "demo-005@yourbank.com",
    },
    {
        "sender": "Mike Thompson <mike.t@designstudio.co>",
        "recipient": "you@yourcompany.com",
        "subject": "Lunch next week?",
        "body": (
            "Hey!\n\n"
            "It's been a while — want to grab lunch next week? I'm free Tuesday or Thursday. "
            "There's that new place on 5th we've been meaning to try.\n\n"
            "Let me know what works!\n\n"
            "Mike"
        ),
        "received_at_offset_hours": 26,
        "message_id": "demo-006@designstudio.co",
    },
    {
        "sender": "hr@yourcompany.com",
        "recipient": "you@yourcompany.com",
        "subject": "Reminder: Annual compliance training due 2026-07-31",
        "body": (
            "This is a reminder that your annual compliance training is due by 2026-07-31. "
            "Please complete the module at https://learn.yourcompany.com/compliance before the deadline. "
            "This is mandatory for all employees. Estimated time: 45 minutes.\n\n"
            "If you have already completed it, please disregard this email."
        ),
        "received_at_offset_hours": 30,
        "message_id": "demo-007@yourcompany.com",
    },
    {
        "sender": "LinkedIn <notifications@linkedin.com>",
        "recipient": "you@yourcompany.com",
        "subject": "You have 3 new connection requests",
        "body": (
            "You have 3 new connection requests waiting.\n\n"
            "See who wants to connect with you on LinkedIn.\n\n"
            "Click here to view your requests."
        ),
        "received_at_offset_hours": 12,
        "message_id": "demo-008@linkedin.com",
    },
    {
        "sender": "procurement@vendorcorp.com",
        "recipient": "you@yourcompany.com",
        "subject": "Contract renewal — 30 days notice required",
        "body": (
            "Dear Customer,\n\n"
            "Your service contract with VendorCorp is up for renewal on 2026-08-15. "
            "Per our agreement, 30 days written notice is required for any changes or cancellation. "
            "Please review the attached terms and confirm renewal at the rate of $4,500.00 per quarter.\n\n"
            "Reply to this email to confirm or discuss."
        ),
        "received_at_offset_hours": 48,
        "message_id": "demo-009@vendorcorp.com",
    },
    {
        "sender": "mom@family.net",
        "recipient": "you@yourcompany.com",
        "subject": "Birthday dinner Sunday!",
        "body": (
            "Hi sweetheart,\n\n"
            "Don't forget — Dad's birthday dinner is this Sunday at 6pm. "
            "I'm making his favorite lasagna. Can you bring a dessert?\n\n"
            "Love you!\n\n"
            "Mom"
        ),
        "received_at_offset_hours": 36,
        "message_id": "demo-010@family.net",
    },
    {
        "sender": "api-status@yourcompany.com",
        "recipient": "you@yourcompany.com",
        "subject": "[INCIDENT] Elevated error rates on checkout API — resolved",
        "body": (
            "Incident #INC-2026-0719-03 has been resolved.\n\n"
            "Duration: 2026-07-19 14:02 to 14:18 UTC (16 minutes)\n"
            "Impact: Elevated 5xx error rates on the checkout endpoint for ~8% of requests.\n"
            "Root cause: A misconfigured rate-limit rule rejected legitimate traffic.\n"
            "Resolution: Rate-limit rule corrected; error rates back to baseline.\n\n"
            "A full postmortem will be published within 48 hours."
        ),
        "received_at_offset_hours": 4,
        "message_id": "demo-011@yourcompany.com",
    },
    {
        "sender": "recruiter@google.com",
        "recipient": "you@yourcompany.com",
        "subject": "Opportunity: Senior role at Google — quick call?",
        "body": (
            "Hi,\n\n"
            "I came across your profile and wanted to reach out about a Senior Software Engineer "
            "role on our Cloud team. The role involves distributed systems at scale and pays "
            "$280k-$340k base depending on level.\n\n"
            "Would you be open to a brief call this week to learn more?\n\n"
            "Best,\n"
            "Jordan Park\n"
            "Technical Recruiter, Google"
        ),
        "received_at_offset_hours": 20,
        "message_id": "demo-012@google.com",
    },
]


def seed_demo_inbox(db: Session, user_id: int | None = None) -> int:
    """
    Seed demo emails if not already present. Idempotent — uses message_id to dedupe.
    Returns the number of new emails inserted.
    """
    existing_ids = {
        row[0] for row in db.execute(select(Email.message_id).where(Email.message_id.isnot(None))).all()
    }
    now = datetime.utcnow()
    inserted = 0
    for demo in DEMO_EMAILS:
        if demo["message_id"] in existing_ids:
            continue
        email = Email(
            message_id=demo["message_id"],
            sender=demo["sender"],
            recipient=demo.get("recipient"),
            subject=demo.get("subject"),
            body=demo["body"],
            received_at=now - timedelta(hours=demo.get("received_at_offset_hours", 0)),
            status="pending",
            urgency="normal",
            user_id=user_id,
        )
        db.add(email)
        inserted += 1
    if inserted:
        db.commit()
        logger.info("Seeded %d demo emails", inserted)
    else:
        logger.info("Demo emails already present; nothing to seed")
    return inserted
