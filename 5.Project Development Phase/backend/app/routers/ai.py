import logging
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User
from app.schemas import SettlementRequest, SettlementResponse
from app.auth import get_current_user, create_audit_log
from app.services.settlement_service import generate_settlement_recommendation
from app.services.gemini_service import get_ai_settlement_recommendation

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/ai", tags=["AI Settlement"])


@router.post("/settlement", response_model=SettlementResponse)
async def get_settlement(
    data: SettlementRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    try:
        ai_result = await get_ai_settlement_recommendation(
            outstanding_amount=data.outstanding_amount,
            monthly_income=data.monthly_income,
            emi_amount=data.emi_amount,
            monthly_expenses=data.monthly_expenses,
            overdue_months=data.overdue_months,
            interest_rate=data.interest_rate,
            credit_score=data.credit_score,
        )
    except Exception as e:
        logger.error("AI settlement analysis failed: %s", e)
        ai_result = None

    recommendation = generate_settlement_recommendation(
        request=data,
        ai_explanation=ai_result.get("ai_explanation") if ai_result else None,
    )

    create_audit_log(
        db, current_user.id, "AI_SETTLEMENT", "settlement", None,
        f"Settlement analysis for ${data.outstanding_amount:,.2f} outstanding",
    )
    db.commit()

    return recommendation
