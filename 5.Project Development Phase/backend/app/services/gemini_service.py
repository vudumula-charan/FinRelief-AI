import json
import logging
import httpx
import asyncio
from datetime import date
from typing import Optional
from app.config import get_settings
from app.services.financial_service import (
    calculate_debt_to_income_ratio,
    calculate_emi_ratio,
    calculate_financial_stress_score,
    calculate_settlement_probability,
    calculate_recommended_settlement_pct,
    calculate_recommended_monthly_payment,
    calculate_suggested_repayment_months,
    get_stress_level,
)

logger = logging.getLogger(__name__)

settings = get_settings()

print("Gemini Key Loaded:", settings.GEMINI_API_KEY[:10] if settings.GEMINI_API_KEY else "None")

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

_client: Optional[httpx.AsyncClient] = None


async def _get_client() -> httpx.AsyncClient:
    global _client
    if _client is None or _client.is_closed:
        _client = httpx.AsyncClient(timeout=60.0)
    return _client


SETTLEMENT_PROMPT = """You are a senior financial advisor specializing in debt relief and settlement negotiation.

Analyze the following financial data and provide a comprehensive settlement recommendation:

Outstanding Amount: ${outstanding_amount:,.2f}
Monthly Income: ${monthly_income:,.2f}
Current EMI: ${emi_amount:,.2f}
Monthly Expenses: ${monthly_expenses:,.2f}
Overdue Months: {overdue_months}
Interest Rate: {interest_rate}%
Credit Score: {credit_score}

Calculate and provide:
1. Debt-to-Income Ratio
2. EMI Ratio
3. Financial Stress Score (0-100)
4. Settlement Probability (0-100%)
5. Recommended Settlement Percentage
6. Recommended Monthly Payment
7. Suggested Repayment Timeline (months)
8. Detailed AI Explanation

Respond in JSON format:
{{
    "debt_to_income_ratio": <number>,
    "emi_ratio": <number>,
    "financial_stress_score": <number>,
    "settlement_probability": <number>,
    "recommended_settlement_pct": <number>,
    "recommended_monthly_payment": <number>,
    "suggested_repayment_months": <number>,
    "ai_explanation": "<detailed markdown explanation>"
}}"""

NEGOTIATION_PROMPT = """You are an expert financial negotiator specializing in debt settlement communications.

Generate a professional {negotiation_type} for the following details:

Lender: {lender_name}
Borrower: {borrower_name}
Outstanding Amount: ${outstanding_amount:,.2f}
Settlement Offer: ${settlement_amount:,.2f} ({settlement_pct}% of outstanding)
Monthly Income: ${monthly_income:,.2f}
Overdue Months: {overdue_months}
Additional Context: {additional_context}

Requirements:
- Professional and respectful tone
- Reference to applicable financial hardship
- Clear settlement proposal
- Request for favorable terms
- Legal compliance awareness
- Personalized based on borrower's situation

Generate a complete, ready-to-send {negotiation_type} with proper formatting."""


def _sanitize_for_prompt(value: str) -> str:
    return value.replace("{", "").replace("}", "").strip()[:500]


async def call_gemini_api(prompt: str, retries: int = 3) -> Optional[str]:
    if (
        not settings.GEMINI_API_KEY
        or settings.GEMINI_API_KEY == "YOUR_GEMINI_APIKEY"
    ):
        logger.warning("Gemini API key not configured correctly")
        return None

    url = GEMINI_API_URL.format(model=settings.GEMINI_MODEL)

    payload = {
        "contents": [
            {
                "parts": [
                    {
                        "text": prompt
                    }
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0.7,
            "topK": 40,
            "topP": 0.95,
            "maxOutputTokens": 4096,
        },
    }

    headers = {
        "x-goog-api-key": settings.GEMINI_API_KEY,
        "Content-Type": "application/json",
    }

    for attempt in range(retries):
        try:
            client = await _get_client()
            response = await client.post(url, json=payload, headers=headers)

            response.raise_for_status()

            data = response.json()

            candidates = data.get("candidates", [])

            if candidates:
                content = candidates[0].get("content", {})
                parts = content.get("parts", [])

                if parts:
                    return parts[0].get("text", "")

            return None

        except httpx.TimeoutException:
            logger.warning(
                "Gemini API timeout on attempt %d/%d",
                attempt + 1,
                retries,
            )

            if attempt < retries - 1:
                await asyncio.sleep(2 ** attempt)
                continue

            return None

        except httpx.HTTPStatusError as e:
            print("\n========== GEMINI ERROR ==========")
            print("Status Code:", e.response.status_code)
            print("Response:", e.response.text)
            print("==================================\n")

            logger.error(
                "Gemini API HTTP error on attempt %d/%d: %s",
                attempt + 1,
                retries,
                e,
            )

            if attempt < retries - 1:
                await asyncio.sleep(2 ** attempt)
                continue

            return None

        except Exception as e:
            import traceback

            traceback.print_exc()

            logger.error(
                "Gemini API unexpected error on attempt %d/%d: %s",
                attempt + 1,
                retries,
                e,
            )

            if attempt < retries - 1:
                await asyncio.sleep(2 ** attempt)
                continue

            return None

    return None


def parse_ai_json_response(text: str) -> Optional[dict]:
    if not text:
        return None

    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start != -1 and end > start:
            return json.loads(text[start:end])
    except json.JSONDecodeError:
        pass

    return None


async def get_ai_settlement_recommendation(
    outstanding_amount: float,
    monthly_income: float,
    emi_amount: float,
    monthly_expenses: float,
    overdue_months: int,
    interest_rate: float,
    credit_score: Optional[int] = None,
) -> dict:
    prompt = SETTLEMENT_PROMPT.format(
        outstanding_amount=outstanding_amount,
        monthly_income=monthly_income,
        emi_amount=emi_amount,
        monthly_expenses=monthly_expenses,
        overdue_months=overdue_months,
        interest_rate=interest_rate,
        credit_score=credit_score or "Not provided",
    )

    ai_response = await call_gemini_api(prompt)

    if ai_response:
        parsed = parse_ai_json_response(ai_response)
        if parsed:
            parsed["ai_explanation"] = parsed.get("ai_explanation", ai_response)
            return parsed

    dti = calculate_debt_to_income_ratio(emi_amount, monthly_income)
    emi_ratio = calculate_emi_ratio(emi_amount, monthly_income)
    stress = calculate_financial_stress_score(dti, emi_ratio, overdue_months, monthly_income - monthly_expenses, credit_score)
    probability = calculate_settlement_probability(stress, overdue_months, credit_score)
    settlement_pct = calculate_recommended_settlement_pct(outstanding_amount, monthly_income, overdue_months, interest_rate)
    recommended_monthly = calculate_recommended_monthly_payment(monthly_income, monthly_expenses)
    suggested_months = calculate_suggested_repayment_months(outstanding_amount, recommended_monthly, interest_rate)

    return {
        "debt_to_income_ratio": dti,
        "emi_ratio": emi_ratio,
        "financial_stress_score": stress,
        "settlement_probability": probability,
        "recommended_settlement_pct": settlement_pct,
        "recommended_monthly_payment": recommended_monthly,
        "suggested_repayment_months": suggested_months,
        "ai_explanation": f"Analysis completed with financial modeling. Stress Level: {get_stress_level(stress)}. "
                          f"DTI: {dti}%. Consider negotiating a settlement at approximately {settlement_pct}% of the outstanding amount.",
    }


async def get_ai_negotiation_content(
    negotiation_type: str,
    lender_name: str,
    borrower_name: str,
    outstanding_amount: float,
    settlement_amount: float,
    settlement_pct: float,
    monthly_income: float,
    overdue_months: int,
    additional_context: str = "",
) -> str:
    prompt = NEGOTIATION_PROMPT.format(
        negotiation_type=negotiation_type,
        lender_name=lender_name,
        borrower_name=borrower_name,
        outstanding_amount=outstanding_amount,
        settlement_amount=settlement_amount,
        settlement_pct=settlement_pct,
        monthly_income=monthly_income,
        overdue_months=overdue_months,
        additional_context=_sanitize_for_prompt(additional_context or "None provided"),
    )

    ai_response = await call_gemini_api(prompt)

    if ai_response:
        return ai_response.strip()

    return _generate_fallback_negotiation(
        negotiation_type, lender_name, borrower_name,
        outstanding_amount, settlement_amount, settlement_pct,
        monthly_income, overdue_months,
    )


def _generate_fallback_negotiation(
    negotiation_type: str,
    lender_name: str,
    borrower_name: str,
    outstanding_amount: float,
    settlement_amount: float,
    settlement_pct: float,
    monthly_income: float,
    overdue_months: int,
) -> str:
    today = date.today().strftime("%B %d, %Y")

    if negotiation_type.lower() == "settlement letter":
        return f"""SETTLEMENT PROPOSAL LETTER

Date: {today}

To: {lender_name}
From: {borrower_name}

RE: Debt Settlement Proposal - Account Review

Dear Sir/Madam,

I am writing to formally propose a settlement arrangement for the outstanding debt associated with my account.

Current Outstanding Amount: ${outstanding_amount:,.2f}
Proposed Settlement Amount: ${settlement_amount:,.2f} ({settlement_pct}% of outstanding)

Due to ongoing financial hardships, I am unable to meet the current repayment obligations. My current monthly income is ${monthly_income:,.2f}, which limits my capacity for the existing payment structure.

I respectfully request that {lender_name} consider the following terms:

1. Acceptance of the settlement amount of ${settlement_amount:,.2f} as full and final payment
2. A structured repayment plan over the coming months
3. Removal of negative credit reporting upon completion of settlement

This proposal represents my genuine commitment to resolving this debt responsibly. I am prepared to provide supporting financial documentation upon request.

I look forward to reaching a mutually agreeable resolution.

Sincerely,
{borrower_name}"""

    return f"""NEGOTIATION CORRESPONDENCE

Date: {today}

To: {lender_name}
From: {borrower_name}

RE: Request for Debt Restructuring

Dear {lender_name} Team,

I am writing regarding my account with your institution, which currently carries an outstanding balance of ${outstanding_amount:,.2f}.

Due to unforeseen financial circumstances, I have experienced {overdue_months} months of payment difficulty. My current financial situation requires a restructuring of the existing terms.

I would like to propose the following arrangement:

1. Settlement at {settlement_pct}% of outstanding amount (${settlement_amount:,.2f})
2. Monthly payment capacity of approximately ${monthly_income * 0.3:,.2f}
3. A structured repayment timeline

I am committed to fulfilling this obligation and respectfully request your consideration of these adjusted terms.

Please contact me to discuss this matter further.

Best regards,
{borrower_name}"""
