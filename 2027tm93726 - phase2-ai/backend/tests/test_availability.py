from datetime import date
from sqlalchemy.orm import Session
from main import SessionLocal, Equipment, Loan, LoanStatus, ensure_available

def setup_function():
    # fresh DB per test run (works for sqlite file in demo; in real use, use tmp DB)
    pass

def test_overlap_blocking():
    db: Session = SessionLocal()
    # seed equipment
    eq = Equipment(name="Camera", category="media", condition="good", total_qty=1, is_active=True)
    db.add(eq); db.commit(); db.refresh(eq)
    # existing approved loan for same day
    l = Loan(requester_id=1, equipment_id=eq.id, qty=1,
             start_date=date(2025,11,10), due_date=date(2025,11,12), status=LoanStatus.approved)
    db.add(l); db.commit()
    # new request overlapping inclusive should fail
    try:
        ensure_available(db, eq.id, 1, date(2025,11,12), date(2025,11,13))
        assert False, "Should have raised"
    except Exception as e:
        assert "available" in str(e)

def test_non_overlap_allows():
    db: Session = SessionLocal()
    eq = Equipment(name="Ball", category="sports", condition="good", total_qty=2, is_active=True)
    db.add(eq); db.commit(); db.refresh(eq)
    # existing issued loan
    l = Loan(requester_id=1, equipment_id=eq.id, qty=1,
             start_date=date(2025,11,1), due_date=date(2025,11,2), status=LoanStatus.issued)
    db.add(l); db.commit()
    # new request non-overlapping is ok
    ensure_available(db, eq.id, 2, date(2025,11,3), date(2025,11,5))
