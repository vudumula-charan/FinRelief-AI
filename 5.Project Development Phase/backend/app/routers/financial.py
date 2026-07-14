from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import Borrower, FinancialHealth, Loan, User
from app.schemas import (
    FinancialHealthRequest, FinancialHealthResponse,
)
from app.auth import get_current_user, create_audit_log
from app.services.financial_service import (
    calculate_debt_to_income_ratio,
    calculate_emi_ratio,
    calculate_financial_stress_score,
    calculate_settlement_probability,
    calculate_recommended_settlement_pct,
    calculate_recommended_monthly_payment,
    calculate_suggested_repayment_months,
    calculate_financial_health_score,
)

router = APIRouter(prefix="/api/financial", tags=["Financial Health"])


@router.post("/health", response_model=FinancialHealthResponse)
def assess_financial_health(
    data: FinancialHealthRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrower = db.query(Borrower).filter(
        Borrower.id == data.borrower_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not borrower:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrower not found")

    loans = db.query(Loan).filter(Loan.borrower_id == borrower.id).all()
    max_overdue = max((l.overdue_months for l in loans), default=0)
    avg_interest = (sum(l.interest_rate for l in loans) / len(loans)) if loans else 12.0
    total_outstanding = sum(l.outstanding_amount for l in loans) if loans else data.total_emi * 12

    monthly_savings = data.monthly_income - data.monthly_expenses - data.total_emi
    dti = calculate_debt_to_income_ratio(data.total_emi, data.monthly_income)
    emi_ratio = calculate_emi_ratio(data.total_emi, data.monthly_income)
    stress = calculate_financial_stress_score(dti, emi_ratio, max_overdue, monthly_savings, borrower.credit_score)
    probability = calculate_settlement_probability(stress, max_overdue, borrower.credit_score)
    settlement_pct = calculate_recommended_settlement_pct(
        total_outstanding, data.monthly_income, max_overdue, avg_interest
    )
    recommended_monthly = calculate_recommended_monthly_payment(data.monthly_income, data.monthly_expenses)
    suggested_months = calculate_suggested_repayment_months(
        total_outstanding, recommended_monthly, avg_interest
    )
    health_score = calculate_financial_health_score(dti, monthly_savings, data.monthly_income, max_overdue)

    existing = db.query(FinancialHealth).filter(
        FinancialHealth.borrower_id == data.borrower_id,
    ).first()

    if existing:
        existing.monthly_income = data.monthly_income
        existing.monthly_expenses = data.monthly_expenses
        existing.total_emi = data.total_emi
        existing.monthly_savings = monthly_savings
        existing.debt_to_income_ratio = dti
        existing.emi_ratio = emi_ratio
        existing.financial_stress_score = stress
        existing.financial_health_score = health_score
        existing.settlement_probability = probability
        existing.recommended_settlement_pct = settlement_pct
        existing.recommended_monthly_payment = recommended_monthly
        existing.suggested_repayment_months = suggested_months
        db.commit()
        db.refresh(existing)
        record = existing
    else:
        record = FinancialHealth(
            borrower_id=data.borrower_id,
            monthly_income=data.monthly_income,
            monthly_expenses=data.monthly_expenses,
            total_emi=data.total_emi,
            monthly_savings=monthly_savings,
            debt_to_income_ratio=dti,
            emi_ratio=emi_ratio,
            financial_stress_score=stress,
            financial_health_score=health_score,
            settlement_probability=probability,
            recommended_settlement_pct=settlement_pct,
            recommended_monthly_payment=recommended_monthly,
            suggested_repayment_months=suggested_months,
        )
        db.add(record)
        db.commit()
        db.refresh(record)

    create_audit_log(
        db, current_user.id, "FINANCIAL_ASSESSMENT", "financial_health",
        record.id, f"Financial assessment for borrower {data.borrower_id}",
    )
    db.commit()

    return FinancialHealthResponse(
        id=record.id,
        borrower_id=record.borrower_id,
        monthly_income=record.monthly_income,
        monthly_expenses=record.monthly_expenses,
        total_emi=record.total_emi,
        monthly_savings=record.monthly_savings,
        debt_to_income_ratio=record.debt_to_income_ratio,
        emi_ratio=record.emi_ratio,
        financial_stress_score=record.financial_stress_score,
        financial_health_score=record.financial_health_score,
        settlement_probability=record.settlement_probability,
        recommended_settlement_pct=record.recommended_settlement_pct,
        recommended_monthly_payment=record.recommended_monthly_payment,
        suggested_repayment_months=record.suggested_repayment_months,
        assessment_date=record.assessment_date,
    )


@router.get("/health/{borrower_id}", response_model=FinancialHealthResponse)
def get_financial_health(
    borrower_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrower = db.query(Borrower).filter(
        Borrower.id == borrower_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not borrower:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrower not found")

    record = db.query(FinancialHealth).filter(
        FinancialHealth.borrower_id == borrower_id,
    ).first()

    if not record:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No financial assessment found for this borrower")

    return FinancialHealthResponse(
        id=record.id,
        borrower_id=record.borrower_id,
        monthly_income=record.monthly_income,
        monthly_expenses=record.monthly_expenses,
        total_emi=record.total_emi,
        monthly_savings=record.monthly_savings,
        debt_to_income_ratio=record.debt_to_income_ratio,
        emi_ratio=record.emi_ratio,
        financial_stress_score=record.financial_stress_score,
        financial_health_score=record.financial_health_score,
        settlement_probability=record.settlement_probability,
        recommended_settlement_pct=record.recommended_settlement_pct,
        recommended_monthly_payment=record.recommended_monthly_payment,
        suggested_repayment_months=record.suggested_repayment_months,
        assessment_date=record.assessment_date,
    )
