"""Unit tests for the follow-up service (uses fresh_db fixture)."""
from __future__ import annotations

from datetime import datetime, timedelta

from app.services import followup_service
from app.models import FollowUp


def test_process_overdue_flips_past_due(fresh_db):
    now = datetime.utcnow()
    # One overdue, one future
    fu_old = FollowUp(email_id=None, due_at=now - timedelta(hours=2), status="pending")
    fu_new = FollowUp(email_id=None, due_at=now + timedelta(hours=2), status="pending")
    # email_id is NOT NULL FK — but we test process_overdue directly on rows that
    # already exist via a created email. Instead, insert real emails first.
    from app.models import Email
    e1 = Email(sender="a@x.com", body="b")
    e2 = Email(sender="b@x.com", body="b")
    fresh_db.add_all([e1, e2])
    fresh_db.commit()
    fu1 = FollowUp(email_id=e1.id, due_at=now - timedelta(hours=2), status="pending")
    fu2 = FollowUp(email_id=e2.id, due_at=now + timedelta(hours=2), status="pending")
    fresh_db.add_all([fu1, fu2])
    fresh_db.commit()

    flipped = followup_service.process_overdue(fresh_db)
    assert flipped == 1
    fresh_db.refresh(fu1)
    fresh_db.refresh(fu2)
    assert fu1.status == "overdue"
    assert fu2.status == "pending"


def test_update_status_valid(fresh_db):
    from app.models import Email
    e = Email(sender="a@x.com", body="b")
    fresh_db.add(e)
    fresh_db.commit()
    fu = FollowUp(email_id=e.id, due_at=datetime.utcnow() + timedelta(hours=1), status="pending")
    fresh_db.add(fu)
    fresh_db.commit()

    updated = followup_service.update_status(fresh_db, fu, "done", notes="handled")
    assert updated.status == "done"
    assert updated.notes == "handled"


def test_update_status_invalid_raises(fresh_db):
    from app.models import Email
    e = Email(sender="a@x.com", body="b")
    fresh_db.add(e)
    fresh_db.commit()
    fu = FollowUp(email_id=e.id, due_at=datetime.utcnow() + timedelta(hours=1), status="pending")
    fresh_db.add(fu)
    fresh_db.commit()

    import pytest
    with pytest.raises(ValueError):
        followup_service.update_status(fresh_db, fu, "bogus_status")
