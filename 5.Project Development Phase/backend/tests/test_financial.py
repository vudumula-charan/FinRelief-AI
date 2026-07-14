import pytest
from app.services.financial_service import (
    calculate_debt_to_income_ratio,
    calculate_emi_ratio,
    calculate_financial_stress_score,
    calculate_settlement_probability,
    calculate_recommended_settlement_pct,
    calculate_recommended_monthly_payment,
    calculate_suggested_repayment_months,
    calculate_financial_health_score,
    get_stress_level,
)


class TestDebtToIncomeRatio:
    def test_normal_ratio(self):
        assert calculate_debt_to_income_ratio(1500, 5000) == 30.0

    def test_high_ratio(self):
        assert calculate_debt_to_income_ratio(3000, 5000) == 60.0

    def test_zero_income(self):
        assert calculate_debt_to_income_ratio(1500, 0) == 100.0

    def test_zero_emi(self):
        assert calculate_debt_to_income_ratio(0, 5000) == 0.0

    def test_negative_income(self):
        assert calculate_debt_to_income_ratio(1500, -100) == 100.0


class TestEmiRatio:
    def test_normal(self):
        assert calculate_emi_ratio(1500, 5000) == 30.0

    def test_zero_income(self):
        assert calculate_emi_ratio(1500, 0) == 100.0


class TestFinancialStressScore:
    def test_low_stress(self):
        score = calculate_financial_stress_score(
            debt_to_income=25, emi_ratio=25, overdue_months=0,
            monthly_savings=1000, credit_score=750,
        )
        assert score >= 80

    def test_high_stress(self):
        score = calculate_financial_stress_score(
            debt_to_income=70, emi_ratio=70, overdue_months=12,
            monthly_savings=-500, credit_score=450,
        )
        assert score <= 20

    def test_moderate_stress(self):
        score = calculate_financial_stress_score(
            debt_to_income=45, emi_ratio=45, overdue_months=3,
            monthly_savings=100, credit_score=600,
        )
        assert 30 <= score <= 70

    def test_no_credit_score(self):
        score = calculate_financial_stress_score(
            debt_to_income=30, emi_ratio=30, overdue_months=0,
            monthly_savings=500, credit_score=None,
        )
        assert score > 0


class TestSettlementProbability:
    def test_high_probability(self):
        prob = calculate_settlement_probability(80, 12, 450)
        assert prob >= 80

    def test_low_probability(self):
        prob = calculate_settlement_probability(20, 0, 750)
        assert prob <= 60

    def test_max_probability(self):
        prob = calculate_settlement_probability(100, 24, 300)
        assert prob <= 95.0


class TestRecommendedSettlementPct:
    def test_high_outstanding(self):
        pct = calculate_recommended_settlement_pct(500000, 3000, 12, 15)
        assert pct >= 40

    def test_low_outstanding(self):
        pct = calculate_recommended_settlement_pct(10000, 8000, 0, 8)
        assert pct <= 40

    def test_max_pct(self):
        pct = calculate_recommended_settlement_pct(1000000, 2000, 24, 20)
        assert pct <= 70

    def test_zero_income(self):
        pct = calculate_recommended_settlement_pct(10000, 0, 0, 10)
        assert pct == 50.0


class TestRecommendedMonthlyPayment:
    def test_normal(self):
        payment = calculate_recommended_monthly_payment(5000, 2000)
        assert payment == 900.0

    def test_zero_disposable(self):
        payment = calculate_recommended_monthly_payment(2000, 2000)
        assert payment == 0.0

    def test_negative_disposable(self):
        payment = calculate_recommended_monthly_payment(1000, 2000)
        assert payment == 0.0


class TestSuggestedRepaymentMonths:
    def test_short_repayment(self):
        months = calculate_suggested_repayment_months(10000, 1000, 12)
        assert months >= 6

    def test_long_repayment(self):
        months = calculate_suggested_repayment_months(1000000, 500, 12)
        assert months >= 6
        assert months <= 120

    def test_zero_payment(self):
        months = calculate_suggested_repayment_months(10000, 0, 12)
        assert months == 60

    def test_zero_interest(self):
        months = calculate_suggested_repayment_months(12000, 1000, 0)
        assert months == 12


class TestFinancialHealthScore:
    def test_good_health(self):
        score = calculate_financial_health_score(25, 1000, 5000, 0)
        assert score >= 80

    def test_poor_health(self):
        score = calculate_financial_health_score(70, -500, 3000, 12)
        assert score <= 30

    def test_perfect_scenario(self):
        score = calculate_financial_health_score(10, 2000, 10000, 0)
        assert score >= 90


class TestStressLevel:
    def test_low(self):
        assert get_stress_level(80) == "Low"

    def test_moderate(self):
        assert get_stress_level(60) == "Moderate"

    def test_high(self):
        assert get_stress_level(30) == "High"

    def test_critical(self):
        assert get_stress_level(10) == "Critical"
