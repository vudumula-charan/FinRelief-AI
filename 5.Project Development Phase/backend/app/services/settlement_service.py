from app.services.financial_service import (
    calculate_debt_to_income_ratio,
    calculate_emi_ratio,
    calculate_financial_stress_score,
    calculate_settlement_probability,
    calculate_recommended_settlement_pct,
    calculate_recommended_monthly_payment,
    calculate_suggested_repayment_months,
)
from app.schemas import SettlementRequest, SettlementResponse


def generate_settlement_recommendation(
    request: SettlementRequest,
    ai_explanation: str = None,
) -> SettlementResponse:
    dti = calculate_debt_to_income_ratio(request.emi_amount, request.monthly_income)
    emi_ratio = calculate_emi_ratio(request.emi_amount, request.monthly_income)

    stress = calculate_financial_stress_score(
        debt_to_income=dti,
        emi_ratio=emi_ratio,
        overdue_months=request.overdue_months,
        monthly_savings=request.monthly_income - request.monthly_expenses,
        credit_score=request.credit_score,
    )

    probability = calculate_settlement_probability(
        financial_stress=stress,
        overdue_months=request.overdue_months,
        credit_score=request.credit_score,
    )

    settlement_pct = calculate_recommended_settlement_pct(
        outstanding=request.outstanding_amount,
        monthly_income=request.monthly_income,
        overdue_months=request.overdue_months,
        interest_rate=request.interest_rate,
    )

    recommended_monthly = calculate_recommended_monthly_payment(
        monthly_income=request.monthly_income,
        monthly_expenses=request.monthly_expenses,
    )

    suggested_months = calculate_suggested_repayment_months(
        outstanding=request.outstanding_amount,
        recommended_monthly=recommended_monthly,
        interest_rate=request.interest_rate,
    )

    if ai_explanation is None:
        ai_explanation = _generate_default_explanation(
            dti, emi_ratio, stress, probability,
            settlement_pct, recommended_monthly, suggested_months,
            request.outstanding_amount,
        )

    return SettlementResponse(
        debt_to_income_ratio=dti,
        emi_ratio=emi_ratio,
        financial_stress_score=stress,
        settlement_probability=probability,
        recommended_settlement_pct=settlement_pct,
        recommended_monthly_payment=recommended_monthly,
        suggested_repayment_months=suggested_months,
        ai_explanation=ai_explanation,
    )


def _generate_default_explanation(
    dti: float,
    emi_ratio: float,
    stress: float,
    probability: float,
    settlement_pct: float,
    recommended_monthly: float,
    suggested_months: int,
    outstanding: float,
) -> str:
    lines = [
        "**Financial Analysis Summary**",
        "",
        f"Your Debt-to-Income ratio stands at {dti}%, which indicates {'a concerning' if dti > 50 else 'a manageable'} debt burden relative to your income.",
        f"Your EMI ratio of {emi_ratio}% {'exceeds' if emi_ratio > 40 else 'is within'} the recommended threshold of 40%.",
        f"The Financial Stress Score is calculated at {stress}/100, reflecting {'significant' if stress < 40 else 'moderate'} financial pressure.",
        "",
        "**Settlement Analysis**",
        f"Based on current financial indicators, the estimated settlement probability is {probability}%.",
        f"A recommended settlement of {settlement_pct}% of the outstanding amount (${outstanding * settlement_pct / 100:,.2f} of ${outstanding:,.2f}) is suggested.",
        f"An affordable monthly payment of ${recommended_monthly:,.2f} over {suggested_months} months is recommended for a structured repayment plan.",
        "",
        "**Recommendation**",
        "Consider negotiating with your lender for a reduced settlement amount or a restructured payment plan based on these figures.",
    ]
    return "\n".join(lines)
