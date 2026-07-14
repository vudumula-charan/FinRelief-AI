from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    USER = "user"


class LoanType(str, enum.Enum):
    PERSONAL = "personal"
    HOME = "home"
    CAR = "car"
    EDUCATION = "education"
    BUSINESS = "business"
    CREDIT_CARD = "credit_card"
    MEDICAL = "medical"
    OTHER = "other"


class LoanStatus(str, enum.Enum):
    ACTIVE = "active"
    CLOSED = "closed"
    DEFAULTED = "defaulted"
    RESTRUCTURED = "restructured"
    SETTLED = "settled"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(20), default=UserRole.USER.value)
    is_active = Column(Boolean, default=True)
    phone = Column(String(20), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    refresh_tokens = relationship("RefreshToken", back_populates="user", cascade="all, delete-orphan")
    borrowers = relationship("Borrower", back_populates="user", cascade="all, delete-orphan")
    audit_logs = relationship("AuditLog", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, email='{self.email}', role='{self.role}')>"


class RefreshToken(Base):
    __tablename__ = "refresh_tokens"
    __table_args__ = (
        Index("ix_refresh_tokens_user_id_is_revoked", "user_id", "is_revoked"),
    )

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String(500), unique=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    expires_at = Column(DateTime(timezone=True), nullable=False)
    is_revoked = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="refresh_tokens")

    def __repr__(self) -> str:
        return f"<RefreshToken(id={self.id}, user_id={self.user_id}, revoked={self.is_revoked})>"


class Borrower(Base):
    __tablename__ = "borrowers"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), nullable=True)
    phone = Column(String(20), nullable=True)
    date_of_birth = Column(String(10), nullable=True)
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    state = Column(String(100), nullable=True)
    zip_code = Column(String(10), nullable=True)
    monthly_income = Column(Float, default=0.0)
    employment_status = Column(String(50), nullable=True)
    employer_name = Column(String(200), nullable=True)
    credit_score = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="borrowers")
    loans = relationship("Loan", back_populates="borrower", cascade="all, delete-orphan")
    financial_health = relationship("FinancialHealth", back_populates="borrower", cascade="all, delete-orphan")
    negotiations = relationship("NegotiationHistory", back_populates="borrower", cascade="all, delete-orphan")
    settlement_recommendations = relationship("SettlementRecommendation", back_populates="borrower", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Borrower(id={self.id}, name='{self.first_name} {self.last_name}')>"


class Loan(Base):
    __tablename__ = "loans"
    __table_args__ = (
        Index("ix_loans_borrower_id_status", "borrower_id", "status"),
    )

    id = Column(Integer, primary_key=True, index=True)
    borrower_id = Column(Integer, ForeignKey("borrowers.id"), nullable=False)
    loan_name = Column(String(200), nullable=False)
    lender_name = Column(String(200), nullable=False)
    loan_type = Column(String(30), nullable=False)
    principal_amount = Column(Float, nullable=False)
    outstanding_amount = Column(Float, nullable=False)
    interest_rate = Column(Float, nullable=False)
    emi_amount = Column(Float, nullable=False)
    tenure_months = Column(Integer, nullable=False)
    overdue_months = Column(Integer, default=0)
    status = Column(String(20), default=LoanStatus.ACTIVE.value)
    start_date = Column(String(10), nullable=True)
    end_date = Column(String(10), nullable=True)
    account_number = Column(String(50), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    borrower = relationship("Borrower", back_populates="loans")

    def __repr__(self) -> str:
        return f"<Loan(id={self.id}, name='{self.loan_name}', status='{self.status}')>"


class FinancialHealth(Base):
    __tablename__ = "financial_health"

    id = Column(Integer, primary_key=True, index=True)
    borrower_id = Column(Integer, ForeignKey("borrowers.id"), nullable=False, index=True)
    monthly_income = Column(Float, default=0.0)
    monthly_expenses = Column(Float, default=0.0)
    total_emi = Column(Float, default=0.0)
    monthly_savings = Column(Float, default=0.0)
    debt_to_income_ratio = Column(Float, default=0.0)
    emi_ratio = Column(Float, default=0.0)
    financial_stress_score = Column(Float, default=0.0)
    financial_health_score = Column(Float, default=0.0)
    settlement_probability = Column(Float, default=0.0)
    recommended_settlement_pct = Column(Float, default=0.0)
    recommended_monthly_payment = Column(Float, default=0.0)
    suggested_repayment_months = Column(Integer, default=0)
    assessment_date = Column(DateTime(timezone=True), server_default=func.now())

    borrower = relationship("Borrower", back_populates="financial_health")

    def __repr__(self) -> str:
        return f"<FinancialHealth(id={self.id}, borrower_id={self.borrower_id}, health_score={self.financial_health_score})>"


class NegotiationHistory(Base):
    __tablename__ = "negotiation_history"

    id = Column(Integer, primary_key=True, index=True)
    borrower_id = Column(Integer, ForeignKey("borrowers.id"), nullable=False, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=True)
    title = Column(String(200), nullable=False)
    lender_name = Column(String(200), nullable=False)
    negotiation_type = Column(String(50), nullable=False)
    generated_content = Column(Text, nullable=False)
    original_request = Column(Text, nullable=True)
    ai_model_used = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    borrower = relationship("Borrower", back_populates="negotiations")

    def __repr__(self) -> str:
        return f"<NegotiationHistory(id={self.id}, type='{self.negotiation_type}')>"


class SettlementRecommendation(Base):
    __tablename__ = "settlement_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    borrower_id = Column(Integer, ForeignKey("borrowers.id"), nullable=False, index=True)
    loan_id = Column(Integer, ForeignKey("loans.id"), nullable=True)
    outstanding_amount = Column(Float, nullable=False)
    monthly_income = Column(Float, nullable=False)
    emi_amount = Column(Float, nullable=False)
    monthly_expenses = Column(Float, nullable=False)
    overdue_months = Column(Integer, default=0)
    interest_rate = Column(Float, default=0.0)
    credit_score = Column(Integer, nullable=True)
    debt_to_income_ratio = Column(Float, default=0.0)
    emi_ratio = Column(Float, default=0.0)
    financial_stress_score = Column(Float, default=0.0)
    settlement_probability = Column(Float, default=0.0)
    recommended_settlement_pct = Column(Float, default=0.0)
    recommended_monthly_payment = Column(Float, default=0.0)
    suggested_repayment_months = Column(Integer, default=0)
    ai_explanation = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    borrower = relationship("Borrower", back_populates="settlement_recommendations")

    def __repr__(self) -> str:
        return f"<SettlementRecommendation(id={self.id}, borrower_id={self.borrower_id})>"


class AuditLog(Base):
    __tablename__ = "audit_logs"
    __table_args__ = (
        Index("ix_audit_logs_user_id_action", "user_id", "action"),
    )

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    action = Column(String(50), nullable=False)
    entity_type = Column(String(50), nullable=False)
    entity_id = Column(Integer, nullable=True)
    details = Column(Text, nullable=True)
    ip_address = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="audit_logs")

    def __repr__(self) -> str:
        return f"<AuditLog(id={self.id}, action='{self.action}', user_id={self.user_id})>"
