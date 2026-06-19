"""
advisor.py — AI Personal Finance Advisor (Groq edition)
Generates complete monthly investment plans, SIP allocations,
emergency fund targets, insurance gap analysis, and 5-year projections.

Model: llama-3.3-70b-versatile via Groq (free, fast)
All monetary values in Indian Rupees (₹)
"""

from groq import Groq
from dotenv import load_dotenv
import json, os, math

load_dotenv()

client     = Groq(api_key=os.getenv("GROQ_API_KEY"))
GROQ_MODEL = "llama-3.3-70b-versatile"

# ── Constants ──────────────────────────────────────────────────
RISK_PROFILES = {
    "conservative":  "Conservative — Capital preservation, fixed income focus",
    "moderate":      "Moderate — Balanced growth and safety",
    "aggressive":    "Aggressive — Maximum growth, high equity exposure",
}

LIFE_STAGES = {
    "early_career":  "Early Career (22–30 years)",
    "mid_career":    "Mid Career (30–45 years)",
    "pre_retirement":"Pre-Retirement (45–60 years)",
}

GOALS = [
    "Retirement corpus",
    "Child's education",
    "Home purchase",
    "Emergency fund",
    "Wedding",
    "Foreign travel",
    "Car purchase",
    "Early retirement (FIRE)",
    "Passive income",
    "Wealth creation",
]

EXPENSE_CATEGORIES = [
    "Rent / EMI",
    "Food & Groceries",
    "Transport",
    "Utilities",
    "Entertainment",
    "Healthcare",
    "Education / Upskilling",
    "Clothing & Personal Care",
    "Parents / Family support",
    "Subscriptions",
    "Other",
]


# ── Instant calculations (no API) ─────────────────────────────
def calculate_financial_snapshot(profile: dict) -> dict:
    """
    Calculate key financial metrics instantly — no API needed.
    Uses standard Indian personal finance formulas.

    Args:
        profile: Dict with salary, expenses, age, dependents, etc.

    Returns:
        Dict with savings rate, investable surplus, emergency fund target,
        life insurance cover needed, financial health score.
    """
    monthly_income   = profile.get("monthly_income", 0)
    monthly_expenses = profile.get("monthly_expenses", 0)
    age              = profile.get("age", 30)
    dependents       = profile.get("dependents", 0)
    existing_savings = profile.get("existing_savings", 0)
    existing_investments = profile.get("existing_investments", 0)
    has_health_insurance = profile.get("has_health_insurance", False)
    has_life_insurance   = profile.get("has_life_insurance", False)
    existing_emi         = profile.get("existing_emi", 0)

    # Core calculations
    monthly_surplus = monthly_income - monthly_expenses
    savings_rate    = (monthly_surplus / monthly_income * 100) if monthly_income > 0 else 0
    annual_income   = monthly_income * 12

    # Emergency fund: 6 months of expenses (standard rule)
    emergency_fund_target = monthly_expenses * 6

    # Investable surplus after emergency fund contribution
    # If emergency fund not built, allocate 30% of surplus to it
    emergency_fund_gap = max(0, emergency_fund_target - existing_savings)
    monthly_emergency_allocation = min(
        monthly_surplus * 0.30,
        emergency_fund_gap / 12
    ) if emergency_fund_gap > 0 else 0

    investable_surplus = monthly_surplus - monthly_emergency_allocation

    # Life insurance cover: 10–15x annual income (Human Life Value method)
    # More if dependents, less if no dependents
    life_insurance_multiplier = 10 + (dependents * 2)
    life_insurance_cover_needed = annual_income * life_insurance_multiplier

    # Health insurance: ₹5L base, ₹2L per dependent (min recommendation)
    health_cover_needed = 500000 + (dependents * 200000)

    # Financial health score (0–100)
    score = 0
    breakdown = []

    # Savings rate (30 points)
    if savings_rate >= 30:
        score += 30
        breakdown.append({"factor": "Savings Rate", "score": 30, "max": 30,
                          "note": f"{savings_rate:.0f}% — Excellent"})
    elif savings_rate >= 20:
        score += 20
        breakdown.append({"factor": "Savings Rate", "score": 20, "max": 30,
                          "note": f"{savings_rate:.0f}% — Good, target 30%"})
    elif savings_rate >= 10:
        score += 10
        breakdown.append({"factor": "Savings Rate", "score": 10, "max": 30,
                          "note": f"{savings_rate:.0f}% — Below average, target 20%+"})
    else:
        score += 0
        breakdown.append({"factor": "Savings Rate", "score": 0, "max": 30,
                          "note": f"{savings_rate:.0f}% — Critical: saving less than 10%"})

    # Emergency fund (20 points)
    ef_coverage = existing_savings / monthly_expenses if monthly_expenses > 0 else 0
    if ef_coverage >= 6:
        score += 20
        breakdown.append({"factor": "Emergency Fund", "score": 20, "max": 20,
                          "note": f"{ef_coverage:.1f} months covered — Excellent"})
    elif ef_coverage >= 3:
        score += 12
        breakdown.append({"factor": "Emergency Fund", "score": 12, "max": 20,
                          "note": f"{ef_coverage:.1f} months — Good, build to 6 months"})
    else:
        score += 0
        breakdown.append({"factor": "Emergency Fund", "score": 0, "max": 20,
                          "note": f"{ef_coverage:.1f} months — Urgent: build 6-month fund"})

    # Insurance (20 points)
    insurance_score = 0
    if has_health_insurance:
        insurance_score += 10
    if has_life_insurance and dependents > 0:
        insurance_score += 10
    elif has_life_insurance:
        insurance_score += 5
    score += insurance_score
    breakdown.append({"factor": "Insurance Coverage", "score": insurance_score, "max": 20,
                      "note": f"Health: {'Yes' if has_health_insurance else 'No'}, Life: {'Yes' if has_life_insurance else 'No'}"})

    # Debt-to-income ratio (15 points)
    debt_ratio = (existing_emi / monthly_income * 100) if monthly_income > 0 else 0
    if debt_ratio == 0:
        score += 15
        breakdown.append({"factor": "Debt Level", "score": 15, "max": 15,
                          "note": "Debt-free — Excellent"})
    elif debt_ratio <= 30:
        score += 10
        breakdown.append({"factor": "Debt Level", "score": 10, "max": 15,
                          "note": f"EMI is {debt_ratio:.0f}% of income — Manageable"})
    elif debt_ratio <= 50:
        score += 5
        breakdown.append({"factor": "Debt Level", "score": 5, "max": 15,
                          "note": f"EMI is {debt_ratio:.0f}% of income — High, reduce debt"})
    else:
        score += 0
        breakdown.append({"factor": "Debt Level", "score": 0, "max": 15,
                          "note": f"EMI is {debt_ratio:.0f}% of income — Danger zone"})

    # Investments (15 points)
    investment_months = (existing_investments / monthly_income) if monthly_income > 0 else 0
    if investment_months >= 12:
        score += 15
        breakdown.append({"factor": "Investments", "score": 15, "max": 15,
                          "note": f"₹{existing_investments:,.0f} invested — Strong"})
    elif investment_months >= 6:
        score += 8
        breakdown.append({"factor": "Investments", "score": 8, "max": 15,
                          "note": f"₹{existing_investments:,.0f} — Growing, keep investing"})
    else:
        score += 3
        breakdown.append({"factor": "Investments", "score": 3, "max": 15,
                          "note": f"₹{existing_investments:,.0f} — Start investing more"})

    # Health category
    if score >= 75:
        health_label = "Excellent 🟢"
    elif score >= 55:
        health_label = "Good 🟡"
    elif score >= 35:
        health_label = "Needs Work 🟠"
    else:
        health_label = "Critical 🔴"

    return {
        "monthly_surplus":            round(monthly_surplus),
        "savings_rate":               round(savings_rate, 1),
        "annual_income":              round(annual_income),
        "investable_surplus":         round(investable_surplus),
        "monthly_emergency_alloc":    round(monthly_emergency_allocation),
        "emergency_fund_target":      round(emergency_fund_target),
        "emergency_fund_gap":         round(emergency_fund_gap),
        "emergency_fund_months":      round(ef_coverage, 1),
        "life_insurance_needed":      round(life_insurance_cover_needed),
        "health_cover_needed":        round(health_cover_needed),
        "debt_to_income_ratio":       round(debt_ratio, 1),
        "financial_health_score":     score,
        "financial_health_label":     health_label,
        "score_breakdown":            breakdown,
    }


def calculate_5yr_projection(
    monthly_sip: float,
    existing_investments: float,
    equity_pct: float = 0.7,
    debt_pct: float = 0.3,
) -> dict:
    """
    Calculate 5-year wealth projection using compound interest.
    Equity assumed 12% CAGR, Debt assumed 7% CAGR (conservative Indian estimates).

    Args:
        monthly_sip:         Monthly investment amount
        existing_investments: Current investment corpus
        equity_pct:          Fraction going to equity (0–1)
        debt_pct:            Fraction going to debt (0–1)

    Returns:
        Dict with year-by-year projections and final corpus
    """
    equity_rate_monthly = 0.12 / 12   # 12% annual → monthly
    debt_rate_monthly   = 0.07 / 12   # 7% annual → monthly

    monthly_equity_sip = monthly_sip * equity_pct
    monthly_debt_sip   = monthly_sip * debt_pct

    existing_equity = existing_investments * equity_pct
    existing_debt   = existing_investments * debt_pct

    projections = []
    total_invested = existing_investments

    for year in range(1, 6):
        months = year * 12

        # Future value of existing corpus
        fv_existing_equity = existing_equity * (1 + equity_rate_monthly) ** months
        fv_existing_debt   = existing_debt   * (1 + debt_rate_monthly)   ** months

        # Future value of SIP contributions (annuity formula)
        fv_sip_equity = monthly_equity_sip * (
            ((1 + equity_rate_monthly) ** months - 1) / equity_rate_monthly
        ) * (1 + equity_rate_monthly)

        fv_sip_debt = monthly_debt_sip * (
            ((1 + debt_rate_monthly) ** months - 1) / debt_rate_monthly
        ) * (1 + debt_rate_monthly)

        total_corpus = fv_existing_equity + fv_existing_debt + fv_sip_equity + fv_sip_debt
        total_invested += monthly_sip * 12
        gains = total_corpus - total_invested

        projections.append({
            "year":           year,
            "total_corpus":   round(total_corpus),
            "total_invested": round(total_invested),
            "total_gains":    round(gains),
            "returns_pct":    round(gains / total_invested * 100, 1) if total_invested > 0 else 0,
        })

    return {
        "year_by_year":   projections,
        "final_corpus":   projections[-1]["total_corpus"],
        "total_invested": projections[-1]["total_invested"],
        "total_gains":    projections[-1]["total_gains"],
        "overall_return": projections[-1]["returns_pct"],
    }


# ── AI Investment Plan Generator ───────────────────────────────
INVESTMENT_SYSTEM = """You are a SEBI-registered financial advisor with 20 years of experience
in Indian personal finance. You specialize in middle-class Indian salaried professionals.
You understand Indian tax laws, mutual funds, PPF, NPS, ELSS, SGB, and insurance products.

Return ONLY valid JSON — no markdown, no extra text.

JSON structure:
{
  "plan_title": "Personalized title",
  "executive_summary": "3-4 sentence overview of the financial situation and strategy",
  "monthly_allocation": {
    "emergency_fund": {"amount": 0, "instrument": "Liquid fund / Savings account", "note": "..."},
    "insurance":      {"amount": 0, "instrument": "Term life / Health insurance", "note": "..."},
    "equity_sip":     {"amount": 0, "instruments": [{"name":"...", "amount":0, "type":"..."}], "note":"..."},
    "debt_sip":       {"amount": 0, "instruments": [{"name":"...", "amount":0, "type":"..."}], "note":"..."},
    "tax_saving":     {"amount": 0, "instruments": [{"name":"...", "amount":0, "section":"..."}], "note":"..."},
    "goal_based":     {"amount": 0, "goals": [{"goal":"...", "amount":0, "instrument":"...", "horizon":"..."}]}
  },
  "priority_actions": [
    {"action": "Do this first", "timeline": "This month", "why": "Because..."}
  ],
  "insurance_recommendations": {
    "term_life": {"cover_amount": 0, "premium_estimate": 0, "recommendation": "..."},
    "health":    {"cover_amount": 0, "premium_estimate": 0, "recommendation": "..."}
  },
  "tax_saving_tips": [
    {"section": "80C", "amount": 0, "instruments": ["ELSS", "PPF"], "note": "..."}
  ],
  "red_flags": ["Financial risk or bad habit to fix immediately"],
  "quick_wins": ["Small action that can be done today with immediate impact"],
  "rm_vs_reality": "One specific example of typical bank RM bad advice vs what you should actually do"
}"""


def generate_investment_plan(profile: dict, snapshot: dict) -> dict:
    """
    Generate a complete personalized investment plan using Groq.

    Args:
        profile:  User financial profile
        snapshot: Pre-calculated financial snapshot from calculate_financial_snapshot()

    Returns:
        Complete investment plan dict
    """
    goals_str = ", ".join(profile.get("goals", ["Wealth creation"]))

    prompt = f"""Generate a complete monthly investment plan for this Indian professional:

PERSONAL DETAILS:
Age: {profile.get('age')} years | Life Stage: {profile.get('life_stage')}
City: {profile.get('city', 'Tier-1 city')} | Dependents: {profile.get('dependents', 0)}
Risk Profile: {RISK_PROFILES.get(profile.get('risk_profile', 'moderate'))}

FINANCIAL SITUATION:
Monthly Income: ₹{profile.get('monthly_income', 0):,.0f}
Monthly Expenses: ₹{profile.get('monthly_expenses', 0):,.0f}
Monthly Surplus: ₹{snapshot['monthly_surplus']:,.0f}
Savings Rate: {snapshot['savings_rate']}%
Investable Surplus: ₹{snapshot['investable_surplus']:,.0f}

EXISTING POSITION:
Savings in Bank: ₹{profile.get('existing_savings', 0):,.0f}
Current Investments: ₹{profile.get('existing_investments', 0):,.0f}
Existing EMI: ₹{profile.get('existing_emi', 0):,.0f}/month
Has Health Insurance: {profile.get('has_health_insurance', False)}
Has Life Insurance: {profile.get('has_life_insurance', False)}
PF / NPS active: {profile.get('has_pf', True)}

FINANCIAL HEALTH:
Score: {snapshot['financial_health_score']}/100 ({snapshot['financial_health_label']})
Emergency Fund: {snapshot['emergency_fund_months']} months (target: 6 months)
Emergency Fund Gap: ₹{snapshot['emergency_fund_gap']:,.0f}
Life Insurance Needed: ₹{snapshot['life_insurance_needed']:,.0f}

GOALS (in order of priority):
{goals_str}

CONSTRAINTS:
- All instruments must be available in India
- Use Indian mutual fund categories (ELSS, Index Fund, Flexi Cap, etc.)
- Tax saving under Section 80C limit is ₹1.5 lakh/year
- Consider NPS for additional ₹50,000 deduction under 80CCD(1B)
- Investable surplus after emergency fund: ₹{snapshot['investable_surplus']:,.0f}/month

Generate a specific, actionable plan with exact rupee amounts for each instrument.
The rm_vs_reality field must be specific to this person's situation.
Return the complete JSON."""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": INVESTMENT_SYSTEM},
            {"role": "user",   "content": prompt},
        ],
        temperature=0.3,
        max_tokens=3000,
    )
    result = json.loads(response.choices[0].message.content)

    # Ensure all required keys exist
    result.setdefault("plan_title",               "Your Personalized Investment Plan")
    result.setdefault("executive_summary",        "")
    result.setdefault("monthly_allocation",       {})
    result.setdefault("priority_actions",         [])
    result.setdefault("insurance_recommendations",{})
    result.setdefault("tax_saving_tips",          [])
    result.setdefault("red_flags",                [])
    result.setdefault("quick_wins",               [])
    result.setdefault("rm_vs_reality",            "")
    return result


# ── Goal-specific deep dive ────────────────────────────────────
def generate_goal_plan(
    goal: str,
    target_amount: float,
    target_years: int,
    monthly_income: float,
    risk_profile: str,
) -> dict:
    """Generate a detailed plan for a single financial goal."""

    # Calculate required monthly SIP for this goal
    # Using 12% return for equity, 7% for debt
    rate = 0.12 / 12 if risk_profile == "aggressive" else (
           0.09 / 12 if risk_profile == "moderate" else 0.07 / 12)
    n    = target_years * 12

    if rate > 0:
        required_sip = target_amount * rate / ((1 + rate) ** n - 1)
    else:
        required_sip = target_amount / n

    prompt = f"""Generate a detailed savings and investment plan for this specific goal:

GOAL: {goal}
TARGET AMOUNT: ₹{target_amount:,.0f}
TIME HORIZON: {target_years} years
MONTHLY INCOME: ₹{monthly_income:,.0f}
RISK PROFILE: {risk_profile}
REQUIRED MONTHLY SIP: ₹{required_sip:,.0f}

Return ONLY valid JSON:
{{
  "goal_summary": "2 sentence summary",
  "required_monthly_sip": {round(required_sip)},
  "recommended_instruments": [
    {{"name": "...", "monthly_amount": 0, "expected_return": "12%", "why": "..."}}
  ],
  "milestones": [
    {{"year": 1, "target_corpus": 0, "note": "..."}}
  ],
  "risk_note": "Key risk for this goal and how to mitigate",
  "alternative_approach": "A different way to achieve the same goal"
}}"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=1000,
    )
    return json.loads(response.choices[0].message.content)


# ── Bank RM reality check ──────────────────────────────────────
def generate_rm_reality_check(profile: dict) -> dict:
    """
    Generate specific examples of bad advice a bank RM would give
    vs what the person should actually do.
    """
    prompt = f"""A bank RM is meeting a {profile.get('age')}-year-old Indian professional
earning ₹{profile.get('monthly_income', 0):,.0f}/month with {profile.get('dependents', 0)} dependents
and ₹{profile.get('existing_savings', 0):,.0f} in savings.

Generate 3 specific examples of bad advice the RM would give vs the correct advice.
Return ONLY valid JSON:
{{
  "rm_bad_advice": [
    {{
      "what_rm_says": "Exact quote of what the RM says",
      "what_rm_earns": "Commission/incentive the RM gets from this",
      "what_you_should_do": "What a fiduciary advisor would recommend instead",
      "money_saved_or_gained": "Estimated annual benefit of correct advice in rupees"
    }}
  ],
  "total_annual_savings": 0,
  "key_insight": "One line takeaway"
}}"""

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": prompt}],
        temperature=0.4,
        max_tokens=1000,
    )
    return json.loads(response.choices[0].message.content)
