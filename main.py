"""
main.py — FastAPI backend for AI Personal Finance Advisor.
Run: python -m uvicorn main:app --reload
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import Optional, List

from advisor import (
    calculate_financial_snapshot,
    calculate_5yr_projection,
    generate_investment_plan,
    generate_goal_plan,
    generate_rm_reality_check,
    RISK_PROFILES, LIFE_STAGES, GOALS,
    GROQ_MODEL,
)

app = FastAPI(
    title="AI Personal Finance Advisor",
    description="Groq-powered Indian personal finance advisor",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ── Request models ─────────────────────────────────────────────
class FinancialProfile(BaseModel):
    # Personal
    age:               int           = Field(..., ge=22, le=65)
    city:              str           = "Bangalore"
    life_stage:        str           = "early_career"
    dependents:        int           = Field(0, ge=0, le=10)
    # Income & expenses
    monthly_income:    float         = Field(..., ge=0)
    monthly_expenses:  float         = Field(..., ge=0)
    existing_emi:      float         = 0
    # Existing position
    existing_savings:  float         = 0
    existing_investments: float      = 0
    # Insurance
    has_health_insurance: bool       = False
    has_life_insurance:   bool       = False
    has_pf:               bool       = True
    # Goals & risk
    risk_profile:      str           = "moderate"
    goals:             List[str]     = ["Wealth creation"]


class GoalRequest(BaseModel):
    goal:           str
    target_amount:  float
    target_years:   int  = Field(..., ge=1, le=30)
    monthly_income: float
    risk_profile:   str  = "moderate"


# ── Endpoints ──────────────────────────────────────────────────
@app.get("/")
def root():
    return {"status": "ok", "model": GROQ_MODEL,
            "message": "AI Personal Finance Advisor is running"}


@app.get("/config")
def config():
    return {
        "risk_profiles": RISK_PROFILES,
        "life_stages":   LIFE_STAGES,
        "goals":         GOALS,
    }


@app.post("/snapshot")
def snapshot(profile: FinancialProfile):
    """Instant financial health snapshot — no AI, runs in milliseconds."""
    try:
        snap = calculate_financial_snapshot(profile.model_dump())
        return {"success": True, "snapshot": snap}
    except Exception as e:
        raise HTTPException(500, f"Snapshot failed: {e}")


@app.post("/full-plan")
def full_plan(profile: FinancialProfile):
    """Generate complete AI investment plan + 5-year projection."""
    try:
        pd    = profile.model_dump()
        snap  = calculate_financial_snapshot(pd)
        plan  = generate_investment_plan(pd, snap)

        # Calculate total monthly SIP from AI plan
        alloc = plan.get("monthly_allocation", {})
        total_monthly_sip = (
            alloc.get("equity_sip", {}).get("amount", 0) +
            alloc.get("debt_sip",   {}).get("amount", 0) +
            alloc.get("tax_saving", {}).get("amount", 0)
        )

        proj = calculate_5yr_projection(
            monthly_sip          = total_monthly_sip,
            existing_investments = profile.existing_investments,
            equity_pct           = 0.8 if profile.risk_profile == "aggressive" else (
                                   0.6 if profile.risk_profile == "moderate" else 0.4),
            debt_pct             = 0.2 if profile.risk_profile == "aggressive" else (
                                   0.4 if profile.risk_profile == "moderate" else 0.6),
        )

        return {
            "success":    True,
            "model":      GROQ_MODEL,
            "snapshot":   snap,
            "plan":       plan,
            "projection": proj,
        }
    except Exception as e:
        raise HTTPException(500, f"Plan generation failed: {e}")


@app.post("/goal-plan")
def goal_plan(req: GoalRequest):
    """Generate a detailed plan for a single financial goal."""
    try:
        result = generate_goal_plan(
            goal           = req.goal,
            target_amount  = req.target_amount,
            target_years   = req.target_years,
            monthly_income = req.monthly_income,
            risk_profile   = req.risk_profile,
        )
        return {"success": True, **result}
    except Exception as e:
        raise HTTPException(500, f"Goal plan failed: {e}")


@app.post("/rm-reality-check")
def rm_check(profile: FinancialProfile):
    """Generate bank RM bad advice vs what you should actually do."""
    try:
        result = generate_rm_reality_check(profile.model_dump())
        return {"success": True, **result}
    except Exception as e:
        raise HTTPException(500, f"RM check failed: {e}")
