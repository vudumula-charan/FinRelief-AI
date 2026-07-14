from pydantic import BaseModel, EmailStr, Field, field_validator
from typing import Optional, List
from datetime import datetime


class UserBase(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=1, max_length=255)


class UserCreate(UserBase):
    password: str = Field(..., min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain at least one uppercase letter")
        if not any(c.islower() for c in v):
            raise ValueError("Password must contain at least one lowercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain at least one digit")
        return v


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: int
    role: str
    is_active: bool
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenRefreshRequest(BaseModel):
    refresh_token: str


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=128)


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ProfileUpdate(BaseModel):
    full_name: str = Field(..., min_length=1, max_length=255)


class BorrowerBase(BaseModel):
    first_name: str = Field(..., min_length=1, max_length=100)
    last_name: str = Field(..., min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    date_of_birth: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    monthly_income: float = Field(default=0.0, ge=0)
    employment_status: Optional[str] = None
    employer_name: Optional[str] = None
    credit_score: Optional[int] = Field(default=None, ge=300, le=850)


class BorrowerCreate(BorrowerBase):
    pass


class BorrowerUpdate(BaseModel):
    first_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(default=None, min_length=1, max_length=100)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    date_of_birth: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    monthly_income: Optional[float] = Field(default=None, ge=0)
    employment_status: Optional[str] = None
    employer_name: Optional[str] = None
    credit_score: Optional[int] = Field(default=None, ge=300, le=850)


class BorrowerResponse(BorrowerBase):
    id: int
    user_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    loan_count: int = 0
    total_outstanding: float = 0.0

    class Config:
        from_attributes = True


class BorrowerListResponse(BaseModel):
    items: List[BorrowerResponse]
    total: int
    page: int
    per_page: int
    pages: int


class LoanBase(BaseModel):
    loan_name: str = Field(..., min_length=1, max_length=200)
    lender_name: str = Field(..., min_length=1, max_length=200)
    loan_type: str = Field(..., min_length=1, max_length=30)
    principal_amount: float = Field(..., gt=0)
    outstanding_amount: float = Field(..., ge=0)
    interest_rate: float = Field(..., ge=0, le=100)
    emi_amount: float = Field(..., gt=0)
    tenure_months: int = Field(..., gt=0)
    overdue_months: int = Field(default=0, ge=0)
    status: str = Field(default="active")
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    account_number: Optional[str] = None
    notes: Optional[str] = None


class LoanCreate(LoanBase):
    borrower_id: int


class LoanUpdate(BaseModel):
    loan_name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    lender_name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    loan_type: Optional[str] = None
    principal_amount: Optional[float] = Field(default=None, gt=0)
    outstanding_amount: Optional[float] = Field(default=None, ge=0)
    interest_rate: Optional[float] = Field(default=None, ge=0, le=100)
    emi_amount: Optional[float] = Field(default=None, gt=0)
    tenure_months: Optional[int] = Field(default=None, gt=0)
    overdue_months: Optional[int] = Field(default=None, ge=0)
    status: Optional[str] = None
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    account_number: Optional[str] = None
    notes: Optional[str] = None


class LoanResponse(LoanBase):
    id: int
    borrower_id: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class LoanListResponse(BaseModel):
    items: List[LoanResponse]
    total: int
    page: int
    per_page: int
    pages: int


class SettlementRequest(BaseModel):
    outstanding_amount: float = Field(..., gt=0)
    monthly_income: float = Field(..., gt=0)
    emi_amount: float = Field(..., gt=0)
    monthly_expenses: float = Field(..., ge=0)
    overdue_months: int = Field(default=0, ge=0)
    interest_rate: float = Field(..., ge=0, le=100)
    credit_score: Optional[int] = Field(default=None, ge=300, le=850)


class SettlementResponse(BaseModel):
    debt_to_income_ratio: float
    emi_ratio: float
    financial_stress_score: float
    settlement_probability: float
    recommended_settlement_pct: float
    recommended_monthly_payment: float
    suggested_repayment_months: int
    ai_explanation: str


class FinancialHealthRequest(BaseModel):
    borrower_id: int
    monthly_income: float = Field(..., gt=0)
    monthly_expenses: float = Field(..., ge=0)
    total_emi: float = Field(..., ge=0)
    savings: float = Field(default=0.0, ge=0)


class FinancialHealthResponse(BaseModel):
    id: Optional[int] = None
    borrower_id: int
    monthly_income: float
    monthly_expenses: float
    total_emi: float
    monthly_savings: float
    debt_to_income_ratio: float
    emi_ratio: float
    financial_stress_score: float
    financial_health_score: float
    settlement_probability: float
    recommended_settlement_pct: float
    recommended_monthly_payment: float
    suggested_repayment_months: int
    assessment_date: Optional[datetime] = None

    class Config:
        from_attributes = True


class NegotiationRequest(BaseModel):
    borrower_id: int
    loan_id: Optional[int] = None
    lender_name: str = Field(..., min_length=1)
    negotiation_type: str = Field(..., min_length=1)
    additional_context: Optional[str] = None


class NegotiationResponse(BaseModel):
    id: Optional[int] = None
    borrower_id: int
    loan_id: Optional[int] = None
    title: str
    lender_name: str
    negotiation_type: str
    generated_content: str
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class NegotiationListResponse(BaseModel):
    items: List[NegotiationResponse]
    total: int
    page: int
    per_page: int


class DashboardResponse(BaseModel):
    total_loans: int
    total_outstanding: float
    total_principal: float
    average_emi: float
    debt_stress_level: str
    settlement_prediction: float
    monthly_savings: float
    active_borrowers: int
    overdue_loans: int
    loan_distribution: dict
    status_distribution: dict
    top_lenders: list
    recent_activity: list


class AuditLogResponse(BaseModel):
    id: int
    action: str
    entity_type: str
    entity_id: Optional[int] = None
    details: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class PaginationParams(BaseModel):
    page: int = 1
    per_page: int = 10
    search: Optional[str] = None
