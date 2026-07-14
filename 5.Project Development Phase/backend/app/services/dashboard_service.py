from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models import Borrower, Loan, NegotiationHistory, SettlementRecommendation
from app.schemas import DashboardResponse


def get_dashboard_data(db: Session, user_id: int) -> DashboardResponse:
    borrower_ids = [b.id for b in db.query(Borrower.id).filter(Borrower.user_id == user_id).all()]
    active_borrowers = len(borrower_ids)

    if not borrower_ids:
        return DashboardResponse(
            total_loans=0,
            total_outstanding=0.0,
            total_principal=0.0,
            average_emi=0.0,
            debt_stress_level="Low",
            settlement_prediction=0.0,
            monthly_savings=0.0,
            active_borrowers=0,
            overdue_loans=0,
            loan_distribution={},
            status_distribution={},
            top_lenders=[],
            recent_activity=[],
        )

    loans = db.query(Loan).filter(Loan.borrower_id.in_(borrower_ids)).all()

    total_loans = len(loans)
    total_outstanding = sum(l.outstanding_amount for l in loans)
    total_principal = sum(l.principal_amount for l in loans)
    average_emi = sum(l.emi_amount for l in loans) / total_loans if total_loans > 0 else 0.0
    overdue_loans = len([l for l in loans if l.overdue_months > 0])

    stress_level = "Low"
    if total_outstanding > 0:
        avg_overdue = sum(l.overdue_months for l in loans) / total_loans if total_loans > 0 else 0
        if avg_overdue >= 6:
            stress_level = "Critical"
        elif avg_overdue >= 3:
            stress_level = "High"
        elif avg_overdue >= 1:
            stress_level = "Moderate"

    settlement_prediction = 0.0
    if total_outstanding > 0 and total_loans > 0:
        avg_overdue = sum(l.overdue_months for l in loans) / total_loans
        base_pct = 0.35
        if avg_overdue >= 6:
            base_pct = 0.55
        elif avg_overdue >= 3:
            base_pct = 0.45
        elif avg_overdue >= 1:
            base_pct = 0.40
        settlement_prediction = round(total_outstanding * base_pct, 2)

    monthly_savings = max(0, average_emi * 0.15)

    loan_distribution = {}
    for loan in loans:
        lt = loan.loan_type
        loan_distribution[lt] = loan_distribution.get(lt, 0) + loan.outstanding_amount

    status_distribution = {}
    for loan in loans:
        st = loan.status
        status_distribution[st] = status_distribution.get(st, 0) + 1

    lender_totals = {}
    for loan in loans:
        ln = loan.lender_name
        lender_totals[ln] = lender_totals.get(ln, 0) + loan.outstanding_amount
    top_lenders = sorted(
        [{"name": k, "amount": v} for k, v in lender_totals.items()],
        key=lambda x: x["amount"],
        reverse=True,
    )[:5]

    recent_negotiations = db.query(NegotiationHistory).filter(
        NegotiationHistory.borrower_id.in_(borrower_ids)
    ).order_by(NegotiationHistory.created_at.desc()).limit(5).all()

    borrower_map = {b.id: b for b in db.query(Borrower).filter(Borrower.id.in_(borrower_ids)).all()}

    recent_activity = [
        {
            "type": "negotiation",
            "title": n.title,
            "date": n.created_at.isoformat() if n.created_at else "",
        }
        for n in recent_negotiations
    ]

    return DashboardResponse(
        total_loans=total_loans,
        total_outstanding=round(total_outstanding, 2),
        total_principal=round(total_principal, 2),
        average_emi=round(average_emi, 2),
        debt_stress_level=stress_level,
        settlement_prediction=settlement_prediction,
        monthly_savings=round(monthly_savings, 2),
        active_borrowers=active_borrowers,
        overdue_loans=overdue_loans,
        loan_distribution=loan_distribution,
        status_distribution=status_distribution,
        top_lenders=top_lenders,
        recent_activity=recent_activity,
    )
