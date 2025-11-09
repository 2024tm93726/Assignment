# backend/main.py
from datetime import date, datetime
from typing import Optional, List
from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel, Field, validator
from sqlalchemy import (create_engine, Column, Integer, String, Date, DateTime,
                        Boolean, Enum, ForeignKey, or_, func)
from sqlalchemy.orm import sessionmaker, declarative_base, relationship, Session
import enum, hashlib, secrets

DB_URL = "sqlite:///./app.db"
engine = create_engine(DB_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

def hash_pw(p: str) -> str:
    return hashlib.sha256(p.encode()).hexdigest()

TOKENS = {}

class Role(str, enum.Enum):
    student = "student"
    staff = "staff"
    admin = "admin"

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    role = Column(Enum(Role), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

class Equipment(Base):
    __tablename__ = "equipment"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    category = Column(String, nullable=False)
    condition = Column(String, nullable=False)
    total_qty = Column(Integer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

class LoanStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"
    issued = "issued"
    returned = "returned"
    cancelled = "cancelled"

class Loan(Base):
    __tablename__ = "loans"
    id = Column(Integer, primary_key=True)
    requester_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    approver_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    equipment_id = Column(Integer, ForeignKey("equipment.id"), nullable=False)
    qty = Column(Integer, nullable=False)
    start_date = Column(Date, nullable=False)
    due_date = Column(Date, nullable=False)
    issued_at = Column(DateTime, nullable=True)
    returned_at = Column(DateTime, nullable=True)
    status = Column(Enum(LoanStatus), nullable=False, default=LoanStatus.pending)
    notes = Column(String, nullable=True)

    requester = relationship("User", foreign_keys=[requester_id])
    approver = relationship("User", foreign_keys=[approver_id])
    equipment = relationship("Equipment")

Base.metadata.create_all(engine)

class SignupIn(BaseModel):
    name: str
    email: str
    password: str
    role: Role = Role.student

class LoginIn(BaseModel):
    email: str
    password: str

class EquipmentIn(BaseModel):
    name: str
    category: str
    condition: str
    quantity: int = Field(..., gt=0)

class EquipmentOut(BaseModel):
    id: int
    name: str
    category: str
    condition: str
    total_qty: int
    is_active: bool
    class Config:
        orm_mode = True

class LoanCreate(BaseModel):
    equipment_id: int
    qty: int = Field(..., gt=0)
    start_date: date
    due_date: date
    @validator("due_date")
    def _dates(cls, v, values):
        if "start_date" in values and v < values["start_date"]:
            raise ValueError("due_date must be >= start_date")
        return v

class LoanOut(BaseModel):
    id: int
    equipment_id: int
    qty: int
    start_date: date
    due_date: date
    status: LoanStatus
    issued_at: Optional[datetime]
    returned_at: Optional[datetime]
    requester_id: int
    approver_id: Optional[int]
    class Config:
        orm_mode = True

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()

def auth_user(authorization: Optional[str] = Header(None), db: Session = Depends(get_db)) -> User:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing token")
    token = authorization.split(" ", 1)[1]
    uid = TOKENS.get(token)
    if not uid: raise HTTPException(401, "Invalid token")
    user = db.get(User, uid)
    if not user: raise HTTPException(401, "User not found")
    return user

def require_roles(*roles: Role):
    def _wrap(user: User = Depends(auth_user)):
        if user.role not in roles: raise HTTPException(403, "Forbidden")
        return user
    return _wrap

app = FastAPI(title="School Equipment Lending Portal (Core)")

with SessionLocal() as s:
    if not s.query(User).count():
        s.add_all([
            User(name="Admin", email="admin@example.com", password_hash=hash_pw("admin123"), role=Role.admin),
            User(name="Staff", email="staff@example.com", password_hash=hash_pw("staff123"), role=Role.staff),
            User(name="Alice", email="alice@example.com", password_hash=hash_pw("alice123"), role=Role.student),
        ])
        s.commit()

@app.post("/auth/signup")
def signup(payload: SignupIn, user: Optional[User] = Depends(auth_user), db: Session = Depends(get_db)):
    if payload.role in (Role.staff, Role.admin):
        if not user or user.role != Role.admin:
            raise HTTPException(403, "Only admin can create staff/admin")
    if db.query(User).filter_by(email=payload.email).first():
        raise HTTPException(409, "Email already exists")
    u = User(name=payload.name, email=payload.email, password_hash=hash_pw(payload.password), role=payload.role)
    db.add(u); db.commit()
    return {"ok": True, "id": u.id}

@app.post("/auth/login")
def login(payload: LoginIn, db: Session = Depends(get_db)):
    u = db.query(User).filter_by(email=payload.email).first()
    if not u or u.password_hash != hash_pw(payload.password):
        raise HTTPException(401, "Invalid credentials")
    import secrets
    token = secrets.token_hex(16)
    TOKENS[token] = u.id
    return {"access_token": token, "role": u.role, "user_id": u.id}

@app.post("/equipment", response_model=EquipmentOut)
def create_equipment(payload: EquipmentIn, _: User = Depends(require_roles(Role.admin)), db: Session = Depends(get_db)):
    eq = Equipment(name=payload.name, category=payload.category, condition=payload.condition, total_qty=payload.quantity)
    db.add(eq); db.commit(); db.refresh(eq)
    return eq

@app.put("/equipment/{eid}", response_model=EquipmentOut)
def update_equipment(eid: int, payload: EquipmentIn, _: User = Depends(require_roles(Role.admin)), db: Session = Depends(get_db)):
    eq = db.get(Equipment, eid)
    if not eq or not eq.is_active: raise HTTPException(404, "Not found")
    eq.name, eq.category, eq.condition, eq.total_qty = payload.name, payload.category, payload.condition, payload.quantity
    db.commit(); db.refresh(eq)
    return eq

@app.delete("/equipment/{eid}")
def delete_equipment(eid: int, _: User = Depends(require_roles(Role.admin)), db: Session = Depends(get_db)):
    eq = db.get(Equipment, eid)
    if not eq or not eq.is_active: raise HTTPException(404, "Not found")
    eq.is_active = False
    db.commit()
    return {"ok": True}

@app.get("/equipment", response_model=List[EquipmentOut])
def list_equipment(q: Optional[str] = None, category: Optional[str] = None, onlyAvailable: bool = False, db: Session = Depends(get_db)):
    qry = db.query(Equipment).filter(Equipment.is_active == True)
    if q:
        like = f"%{q.lower()}%"
        qry = qry.filter(func.lower(Equipment.name).like(like))
    if category:
        qry = qry.filter(Equipment.category == category)
    items = qry.all()
    if not onlyAvailable: return items
    today = date.today()
    out = []
    for eq in items:
        overlap_sum = db.query(func.coalesce(func.sum(Loan.qty), 0)).filter(
            Loan.equipment_id == eq.id,
            Loan.status.in_([LoanStatus.approved, LoanStatus.issued]),
            ~or_(Loan.due_date < today, Loan.start_date > today)
        ).scalar()
        if eq.total_qty - overlap_sum > 0: out.append(eq)
    return out

@app.get("/equipment/{eid}", response_model=EquipmentOut)
def get_equipment(eid: int, db: Session = Depends(get_db)):
    eq = db.get(Equipment, eid)
    if not eq or not eq.is_active: raise HTTPException(404, "Not found")
    return eq

def ensure_available(db: Session, equipment_id: int, qty: int, start: date, due: date):
    eq = db.get(Equipment, equipment_id)
    if not eq or not eq.is_active: raise HTTPException(404, "Equipment not found")
    if qty <= 0: raise HTTPException(400, "qty must be > 0")
    overlap_sum = db.query(func.coalesce(func.sum(Loan.qty), 0)).filter(
        Loan.equipment_id == equipment_id,
        Loan.status.in_([LoanStatus.approved, LoanStatus.issued]),
        ~or_(Loan.due_date < start, Loan.start_date > due)
    ).scalar()
    available = eq.total_qty - overlap_sum
    if available < qty: raise HTTPException(409, f"Only {available} available for the selected dates")

@app.post("/loans", response_model=LoanOut)
def create_loan(payload: "LoanCreate", me: User = Depends(require_roles(Role.student, Role.staff, Role.admin)), db: Session = Depends(get_db)):
    if (payload.due_date - payload.start_date).days > 90:
        raise HTTPException(400, "Max loan length is 90 days")
    ensure_available(db, payload.equipment_id, payload.qty, payload.start_date, payload.due_date)
    loan = Loan(
        requester_id=me.id,
        equipment_id=payload.equipment_id,
        qty=payload.qty,
        start_date=payload.start_date,
        due_date=payload.due_date,
        status=LoanStatus.pending
    )
    db.add(loan); db.commit(); db.refresh(loan)
    return loan

@app.get("/loans/my", response_model=List[LoanOut])
def my_loans(me: User = Depends(auth_user), db: Session = Depends(get_db)):
    return db.query(Loan).filter(Loan.requester_id == me.id).order_by(Loan.id.desc()).all()

@app.get("/loans", response_model=List[LoanOut])
def all_loans(_: User = Depends(require_roles(Role.staff, Role.admin)), status: Optional[LoanStatus] = None, db: Session = Depends(get_db)):
    q = db.query(Loan).order_by(Loan.id.desc())
    if status: q = q.filter(Loan.status == status)
    return q.all()

def _transition(db: Session, loan_id: int, actor: User, to: "LoanStatus"):
    loan = db.get(Loan, loan_id)
    if not loan: raise HTTPException(404, "Loan not found")
    if to == LoanStatus.approved:
        ensure_available(db, loan.equipment_id, loan.qty, loan.start_date, loan.due_date)
        loan.status = LoanStatus.approved; loan.approver_id = actor.id
    elif to == LoanStatus.rejected:
        loan.status = LoanStatus.rejected; loan.approver_id = actor.id
    elif to == LoanStatus.issued:
        if loan.status != LoanStatus.approved: raise HTTPException(400, "Must be approved first")
        loan.status = LoanStatus.issued; loan.issued_at = datetime.utcnow()
    elif to == LoanStatus.returned:
        if loan.status != LoanStatus.issued: raise HTTPException(400, "Must be issued first")
        loan.status = LoanStatus.returned; loan.returned_at = datetime.utcnow()
    else:
        raise HTTPException(400, "Invalid transition")
    db.commit(); db.refresh(loan); return loan

@app.post("/loans/{loan_id}/approve", response_model=LoanOut)
def approve(loan_id: int, me: User = Depends(require_roles(Role.staff, Role.admin)), db: Session = Depends(get_db)):
    return _transition(db, loan_id, me, LoanStatus.approved)

@app.post("/loans/{loan_id}/reject", response_model=LoanOut)
def reject(loan_id: int, me: User = Depends(require_roles(Role.staff, Role.admin)), db: Session = Depends(get_db)):
    return _transition(db, loan_id, me, LoanStatus.rejected)

@app.post("/loans/{loan_id}/issue", response_model=LoanOut)
def issue(loan_id: int, me: User = Depends(require_roles(Role.staff, Role.admin)), db: Session = Depends(get_db)):
    return _transition(db, loan_id, me, LoanStatus.issued)

@app.post("/loans/{loan_id}/return", response_model=LoanOut)
def return_(loan_id: int, me: User = Depends(require_roles(Role.staff, Role.admin)), db: Session = Depends(get_db)):
    return _transition(db, loan_id, me, LoanStatus.returned)

@app.get("/stats/overview")
def stats(_: User = Depends(require_roles(Role.admin)), db: Session = Depends(get_db)):
    total_eq = db.query(Equipment).filter(Equipment.is_active == True).count()
    on_loan = db.query(func.coalesce(func.sum(Loan.qty), 0)).filter(Loan.status.in_([LoanStatus.approved, LoanStatus.issued])).scalar() or 0
    overdue = db.query(Loan).filter(
        Loan.status.in_([LoanStatus.approved, LoanStatus.issued]),
        Loan.due_date < date.today(),
        Loan.returned_at.is_(None)
    ).count()
    return {"total_equipment": total_eq, "qty_on_loan": on_loan, "overdue_loans": overdue}
