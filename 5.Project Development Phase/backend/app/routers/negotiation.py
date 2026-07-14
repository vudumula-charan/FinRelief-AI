import math
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models import Borrower, Loan, NegotiationHistory, User
from app.schemas import (
    NegotiationRequest, NegotiationResponse, NegotiationListResponse,
)
from app.auth import get_current_user, create_audit_log
from app.services.gemini_service import get_ai_negotiation_content
from app.services.settlement_service import generate_settlement_recommendation
from app.schemas import SettlementRequest

router = APIRouter(prefix="/api/negotiation", tags=["Negotiation"])


@router.post("/generate", response_model=NegotiationResponse, status_code=status.HTTP_201_CREATED)
async def generate_negotiation(
    data: NegotiationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrower = db.query(Borrower).filter(
        Borrower.id == data.borrower_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not borrower:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Borrower not found")

    loan = None
    outstanding = 0.0
    emi = 0.0
    overdue = 0
    interest = 0.0

    if data.loan_id:
        loan = db.query(Loan).filter(
            Loan.id == data.loan_id,
            Loan.borrower_id == data.borrower_id,
        ).first()
        if loan:
            outstanding = loan.outstanding_amount
            emi = loan.emi_amount
            overdue = loan.overdue_months
            interest = loan.interest_rate
    else:
        loans = db.query(Loan).filter(Loan.borrower_id == borrower.id).all()
        if loans:
            outstanding = sum(l.outstanding_amount for l in loans)
            emi = sum(l.emi_amount for l in loans)
            overdue = max((l.overdue_months for l in loans), default=0)
            interest = max((l.interest_rate for l in loans), default=0.0)

    settlement = generate_settlement_recommendation(
        request=SettlementRequest(
            outstanding_amount=max(outstanding, 1.0),
            monthly_income=max(borrower.monthly_income or 1.0, 1.0),
            emi_amount=max(emi, 1.0),
            monthly_expenses=0,
            overdue_months=overdue,
            interest_rate=max(interest, 1.0),
            credit_score=borrower.credit_score,
        )
    )

    settlement_amount = outstanding * (settlement.recommended_settlement_pct / 100)

    content = await get_ai_negotiation_content(
        negotiation_type=data.negotiation_type,
        lender_name=data.lender_name,
        borrower_name=f"{borrower.first_name} {borrower.last_name}",
        outstanding_amount=outstanding,
        settlement_amount=settlement_amount,
        settlement_pct=settlement.recommended_settlement_pct,
        monthly_income=borrower.monthly_income or 0,
        overdue_months=overdue,
        additional_context=data.additional_context or "",
    )

    negotiation = NegotiationHistory(
        borrower_id=borrower.id,
        loan_id=data.loan_id,
        title=f"{data.negotiation_type.title()} - {data.lender_name}",
        lender_name=data.lender_name,
        negotiation_type=data.negotiation_type,
        generated_content=content,
        original_request=data.additional_context,
        ai_model_used="gemini-2.0-flash",
    )
    db.add(negotiation)
    db.commit()
    db.refresh(negotiation)

    create_audit_log(
        db, current_user.id, "GENERATE_NEGOTIATION", "negotiation",
        negotiation.id, f"Generated {data.negotiation_type} for {data.lender_name}",
    )
    db.commit()

    return NegotiationResponse(
        id=negotiation.id,
        borrower_id=negotiation.borrower_id,
        loan_id=negotiation.loan_id,
        title=negotiation.title,
        lender_name=negotiation.lender_name,
        negotiation_type=negotiation.negotiation_type,
        generated_content=negotiation.generated_content,
        created_at=negotiation.created_at,
    )


@router.get("/history", response_model=NegotiationListResponse)
def list_negotiation_history(
    borrower_id: int = Query(None),
    page: int = Query(1, ge=1),
    per_page: int = Query(10, ge=1, le=100),
    search: str = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    borrower_ids = [b.id for b in db.query(Borrower.id).filter(Borrower.user_id == current_user.id).all()]

    if not borrower_ids:
        return NegotiationListResponse(items=[], total=0, page=page, per_page=per_page)

    query = db.query(NegotiationHistory).filter(NegotiationHistory.borrower_id.in_(borrower_ids))

    if borrower_id:
        query = query.filter(NegotiationHistory.borrower_id == borrower_id)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            or_(
                NegotiationHistory.title.ilike(search_term),
                NegotiationHistory.lender_name.ilike(search_term),
                NegotiationHistory.generated_content.ilike(search_term),
            )
        )

    total = query.count()
    items = query.order_by(NegotiationHistory.created_at.desc()).offset((page - 1) * per_page).limit(per_page).all()

    return NegotiationListResponse(
        items=[NegotiationResponse.model_validate(n) for n in items],
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get("/history/{negotiation_id}", response_model=NegotiationResponse)
def get_negotiation(
    negotiation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    negotiation = db.query(NegotiationHistory).join(Borrower).filter(
        NegotiationHistory.id == negotiation_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not negotiation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Negotiation not found")

    return NegotiationResponse.model_validate(negotiation)


@router.delete("/history/{negotiation_id}")
def delete_negotiation(
    negotiation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    negotiation = db.query(NegotiationHistory).join(Borrower).filter(
        NegotiationHistory.id == negotiation_id,
        Borrower.user_id == current_user.id,
    ).first()

    if not negotiation:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Negotiation not found")

    db.delete(negotiation)
    db.commit()

    create_audit_log(
        db, current_user.id, "DELETE_NEGOTIATION", "negotiation",
        negotiation_id, f"Negotiation {negotiation_id} deleted",
    )
    db.commit()

    return {"message": "Negotiation deleted successfully"}
