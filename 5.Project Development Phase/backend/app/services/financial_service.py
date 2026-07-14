import math
from typing import Optional


def calculate_debt_to_income_ratio(total_emi: float, monthly_income: float) -> float:
    if monthly_income <= 0:
        return 100.0
    return round(min((total_emi / monthly_income) * 100, 100.0), 2)


def calculate_emi_ratio(total_emi: float, monthly_income: float) -> float:
    if monthly_income <= 0:
        return 100.0
    return round(min((total_emi / monthly_income) * 100, 100.0), 2)


def calculate_financial_stress_score(
    debt_to_income: float,
    emi_ratio: float,
    overdue_months: int,
    monthly_savings: float,
    credit_score: Optional[int] = None,
) -> float:
    score = 0.0

    if debt_to_income <= 30:
        score += 20
    elif debt_to_income <= 50:
        score += 10
    else:
        score += 0

    if emi_ratio <= 30:
        score += 20
    elif emi_ratio <= 50:
        score += 10
    else:
        score += 0

    if overdue_months == 0:
        score += 25
    elif overdue_months <= 3:
        score += 15
    elif overdue_months <= 6:
        score += 8
    else:
        score += 0

    if monthly_savings > 0:
        score += 15
    else:
        score += 0

    if credit_score:
        if credit_score >= 700:
            score += 20
        elif credit_score >= 600:
            score += 12
        elif credit_score >= 500:
            score += 6
        else:
            score += 0
    else:
        score += 10

    return round(min(score, 100.0), 2)


def calculate_settlement_probability(
    financial_stress: float,
    overdue_months: int,
    credit_score: Optional[int] = None,
) -> float:
    base = 50.0

    if overdue_months >= 12:
        base += 20
    elif overdue_months >= 6:
        base += 12
    elif overdue_months >= 3:
        base += 6

    if financial_stress >= 70:
        base += 15
    elif financial_stress >= 40:
        base += 8

    if credit_score:
        if credit_score < 500:
            base += 10
        elif credit_score < 600:
            base += 5

    return round(min(base, 95.0), 2)


def calculate_recommended_settlement_pct(
    outstanding: float,
    monthly_income: float,
    overdue_months: int,
    interest_rate: float,
) -> float:
    if outstanding <= 0 or monthly_income <= 0:
        return 50.0

    ratio = outstanding / (monthly_income * 12)
    base_pct = 30.0

    if ratio > 3:
        base_pct = 50.0
    elif ratio > 2:
        base_pct = 40.0
    elif ratio > 1:
        base_pct = 35.0

    if overdue_months >= 12:
        base_pct += 10
    elif overdue_months >= 6:
        base_pct += 5

    if interest_rate > 15:
        base_pct += 5
    elif interest_rate > 12:
        base_pct += 3

    return round(min(base_pct, 70.0), 2)


def calculate_recommended_monthly_payment(
    monthly_income: float,
    monthly_expenses: float,
    target_ratio: float = 0.30,
) -> float:
    disposable = monthly_income - monthly_expenses
    if disposable <= 0:
        return 0.0

    recommended = disposable * target_ratio
    return round(max(recommended, 0.0), 2)


def calculate_suggested_repayment_months(
    outstanding: float,
    recommended_monthly: float,
    interest_rate: float,
) -> int:
    if recommended_monthly <= 0:
        return 60

    monthly_rate = interest_rate / 100 / 12
    if monthly_rate == 0:
        months = math.ceil(outstanding / recommended_monthly)
    else:
        monthly_interest = outstanding * monthly_rate
        if recommended_monthly <= monthly_interest:
            return 120
        months = math.ceil(
            -math.log(1 - (outstanding * monthly_rate) / recommended_monthly) / math.log(1 + monthly_rate)
        )

    return min(max(months, 6), 120)


def calculate_financial_health_score(
    debt_to_income: float,
    monthly_savings: float,
    monthly_income: float,
    overdue_months: int,
) -> float:
    score = 100.0

    if debt_to_income > 50:
        score -= 30
    elif debt_to_income > 36:
        score -= 15
    elif debt_to_income > 20:
        score -= 5

    if monthly_income > 0:
        savings_rate = (monthly_savings / monthly_income) * 100
        if savings_rate < 0:
            score -= 25
        elif savings_rate < 10:
            score -= 15
        elif savings_rate < 20:
            score -= 5

    if overdue_months >= 6:
        score -= 25
    elif overdue_months >= 3:
        score -= 15
    elif overdue_months >= 1:
        score -= 5

    return round(max(min(score, 100.0), 0.0), 2)


def get_stress_level(score: float) -> str:
    if score >= 75:
        return "Low"
    elif score >= 50:
        return "Moderate"
    elif score >= 25:
        return "High"
    else:
        return "Critical"
