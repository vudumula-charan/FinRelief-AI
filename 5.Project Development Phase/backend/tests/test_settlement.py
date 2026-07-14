import pytest
from app.services.settlement_service import generate_settlement_recommendation
from app.schemas import SettlementRequest


class TestSettlementRecommendation:
    def test_basic_recommendation(self):
        request = SettlementRequest(
            outstanding_amount=50000,
            monthly_income=5000,
            emi_amount=1500,
            monthly_expenses=2000,
            overdue_months=3,
            interest_rate=12.0,
            credit_score=650,
        )
        result = generate_settlement_recommendation(request)

        assert result.debt_to_income_ratio > 0
        assert result.emi_ratio > 0
        assert 0 <= result.financial_stress_score <= 100
        assert 0 <= result.settlement_probability <= 100
        assert 0 < result.recommended_settlement_pct <= 70
        assert result.recommended_monthly_payment >= 0
        assert result.suggested_repayment_months >= 6
        assert len(result.ai_explanation) > 0

    def test_high_stress_recommendation(self):
        request = SettlementRequest(
            outstanding_amount=500000,
            monthly_income=3000,
            emi_amount=2000,
            monthly_expenses=1000,
            overdue_months=12,
            interest_rate=18.0,
            credit_score=450,
        )
        result = generate_settlement_recommendation(request)

        assert result.financial_stress_score < 50
        assert result.settlement_probability > 60
        assert result.recommended_settlement_pct > 40

    def test_low_stress_recommendation(self):
        request = SettlementRequest(
            outstanding_amount=20000,
            monthly_income=10000,
            emi_amount=500,
            monthly_expenses=3000,
            overdue_months=0,
            interest_rate=8.0,
            credit_score=780,
        )
        result = generate_settlement_recommendation(request)

        assert result.debt_to_income_ratio == 5.0
        assert result.financial_stress_score > 60

    def test_custom_ai_explanation(self):
        request = SettlementRequest(
            outstanding_amount=30000,
            monthly_income=6000,
            emi_amount=1200,
            monthly_expenses=2500,
            overdue_months=6,
            interest_rate=14.0,
        )
        custom_explanation = "Custom AI analysis indicates favorable settlement terms."
        result = generate_settlement_recommendation(request, ai_explanation=custom_explanation)
        assert result.ai_explanation == custom_explanation

    def test_zero_income(self):
        request = SettlementRequest(
            outstanding_amount=50000,
            monthly_income=0.01,
            emi_amount=1500,
            monthly_expenses=2000,
            overdue_months=6,
            interest_rate=15.0,
        )
        result = generate_settlement_recommendation(request)
        assert result.debt_to_income_ratio == 100.0
        assert result.emi_ratio == 100.0
