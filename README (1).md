# 💰 ChethanAIChronicles — AI Personal Finance Advisor

> **I built an AI that showed me I was losing ₹27 Lakhs — my bank RM never told me this.**

A free, open-source AI-powered personal finance advisor built with Python and Groq.
Input your salary, expenses, and goals — get a complete monthly investment plan,
5-year wealth projection, insurance gap analysis, and a Bank RM Reality Check
that shows exactly what commission-driven advice is costing you.

[![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)](https://python.org)
[![Groq](https://img.shields.io/badge/Groq-Free%20API-orange?logo=groq)](https://console.groq.com)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-green?logo=fastapi)](https://fastapi.tiangolo.com)
[![License](https://img.shields.io/badge/License-MIT-yellow)](LICENSE)

---

## 🎬 Watch the Video

[![YouTube Thumbnail](https://img.shields.io/badge/YouTube-Watch%20Now-red?logo=youtube)](https://youtube.com/@chethanaichronicles)

**I Built an AI That Showed Me I Was Losing ₹27 Lakhs — My Bank RM Never Told Me This**

---

## ✨ Features

### 📊 Instant Financial Snapshot (No API — Milliseconds)
- Monthly surplus and savings rate calculation
- Emergency fund gap analysis (6-month target)
- Life insurance cover needed (Human Life Value method)
- Health insurance gap
- Financial Health Score out of 100 across 5 dimensions
- Debt-to-income ratio

### 🤖 AI Investment Plan (Groq + Llama 3.3 70B)
- Complete monthly allocation with exact ₹ amounts per instrument
- Equity SIP recommendations (Index funds, Flexi cap, ELSS)
- Debt allocation (Liquid funds, Short duration)
- Tax saving under Section 80C and 80CCD(1B)
- Emergency fund build-up plan
- Priority actions with timeline and reasoning
- Red flags and quick wins

### 📈 5-Year Wealth Projection (No API)
- Year-by-year corpus growth
- Separate equity (12% CAGR) and debt (7% CAGR) tracking
- Total invested vs total gains breakdown
- Conservative, realistic Indian market estimates

### 🏦 Bank RM Reality Check (The Viral Feature)
- 3 specific scenarios of commission-driven bad advice
- Side-by-side: what your RM says vs what you should do
- Exact ₹ cost of following bad advice annually
- Commission disclosure for each product

### 🎯 Goal-Based Planning
- Single-goal deep dive
- Required monthly SIP calculation
- Year-by-year milestones
- Alternative approaches

---

## 🖥️ UI Options

### Option 1 — WealthMind (Standalone HTML — Recommended)
A premium financial dashboard with:
- Live Bloomberg-style rupee ticker
- Instant stats that update as you type
- Animated SVG health score ring
- Chart.js wealth projection charts
- No Python dependency to run
- Open in any browser — no install needed

### Option 2 — Streamlit (Classic)
Standard Streamlit app with 5 tabs, Plotly charts, and session state.

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10+
- Free Groq API key — [console.groq.com](https://console.groq.com) (no credit card)

### Installation

```bash
# 1. Clone the repo
git clone https://github.com/chethannj/AIFinanceAdvisor.git
cd AIFinanceAdvisor

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment
cp .env.example .env
# Open .env and add your GROQ_API_KEY
```

### Run the App

**Terminal 1 — Start the backend:**
```bash
python -m uvicorn main:app --reload
```
Backend running at → `http://localhost:8000`

**Option A — WealthMind HTML frontend (recommended):**
```bash
# Just open wealthmind-ui.html in your browser
# No Terminal 2 needed
open chethanaifinancialadvisor.html        # Mac
start chethanaifinancialadvisori.html       # Windows
xdg-open chethanaifinancialadvisor.html   # Linux
```

---

## 📁 Project Structure

```
ai-finance-advisor/
│
├── advisor.py            # Core logic — all calculations + Groq API calls
├── main.py               # FastAPI backend — 4 endpoints
├── ui.py                 # Streamlit frontend (optional)
├── wealthmind-ui.html    # Standalone HTML frontend (recommended)
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
└── README.md
```

---

## 🔧 How It Works

```
User Input (form)
      │
      ▼
calculate_financial_snapshot()    ← Instant, no API
      │
      ├── Monthly surplus, savings rate
      ├── Emergency fund gap
      ├── Insurance coverage needed
      └── Financial health score (0–100)
      │
      ▼
generate_investment_plan()        ← Groq API call 1
      │
      ├── Monthly allocation per instrument (₹ amounts)
      ├── Priority actions with timeline
      ├── Red flags and quick wins
      └── Tax saving tips (80C, 80CCD)
      │
      ▼
calculate_5yr_projection()        ← Instant, no API
      │
      └── Year-by-year corpus growth (12% equity, 7% debt)
      │
      ▼
generate_rm_reality_check()       ← Groq API call 2 (parallel)
      │
      └── 3 bad advice scenarios + correct alternatives
```

**Design principle:** Calculate everything possible locally. Use AI only where intelligence is genuinely needed. The instant snapshot and 5-year projection run in milliseconds with zero API cost.

---

## 🌐 API Endpoints

| Method | Endpoint | Description | AI? |
|--------|----------|-------------|-----|
| `GET` | `/` | Health check + model info | No |
| `GET` | `/config` | Dropdown options for UI | No |
| `POST` | `/snapshot` | Instant financial health snapshot | No |
| `POST` | `/full-plan` | Complete plan + projection | Yes (1 call) |
| `POST` | `/goal-plan` | Single goal deep dive | Yes (1 call) |
| `POST` | `/rm-reality-check` | Bank RM bad advice analysis | Yes (1 call) |

### Example Request

```bash
curl -X POST http://localhost:8000/snapshot \
  -H "Content-Type: application/json" \
  -d '{
    "age": 28,
    "monthly_income": 80000,
    "monthly_expenses": 45000,
    "existing_savings": 50000,
    "existing_investments": 100000,
    "has_health_insurance": false,
    "has_life_insurance": false,
    "risk_profile": "moderate",
    "goals": ["Retirement corpus", "Emergency fund"]
  }'
```

### Example Response

```json
{
  "success": true,
  "snapshot": {
    "monthly_surplus": 35000,
    "savings_rate": 43.8,
    "investable_surplus": 24500,
    "emergency_fund_months": 1.1,
    "emergency_fund_target": 270000,
    "emergency_fund_gap": 220000,
    "life_insurance_needed": 960000,
    "health_cover_needed": 500000,
    "financial_health_score": 33,
    "financial_health_label": "Critical 🔴"
  }
}
```

---

## 💡 Financial Health Score Breakdown

| Dimension | Max Points | Criteria |
|-----------|-----------|---------|
| Savings Rate | 30 | ≥30% = 30pts, ≥20% = 20pts, ≥10% = 10pts |
| Emergency Fund | 20 | ≥6 months = 20pts, ≥3 months = 12pts |
| Insurance Coverage | 20 | Health = 10pts, Life = 10pts |
| Debt-to-Income | 15 | 0% = 15pts, ≤30% = 10pts, ≤50% = 5pts |
| Existing Investments | 15 | ≥12mo income = 15pts, ≥6mo = 8pts |
| **Total** | **100** | |

**Score labels:** 75–100 = Excellent 🟢 · 55–74 = Good 🟡 · 35–54 = Needs Work 🟠 · 0–34 = Critical 🔴

---

## 🤖 Groq Model Configuration

Change `GROQ_MODEL` in `advisor.py` to switch models:

```python
GROQ_MODEL = "llama-3.3-70b-versatile"   # Default — best quality
# GROQ_MODEL = "llama-3.1-8b-instant"    # Ultra fast, lighter responses
# GROQ_MODEL = "mixtral-8x7b-32768"      # Long context (32k tokens)
# GROQ_MODEL = "gemma2-9b-it"            # Google model via Groq
```

All models are **free** on Groq's free tier (~14,400 requests/day).

---

## 📦 Dependencies

```
groq>=0.9.0          # Groq Python SDK
fastapi>=0.110.0     # API framework
uvicorn>=0.29.0      # ASGI server
streamlit>=1.35.0    # Streamlit UI (optional)
python-dotenv>=1.0.0 # Environment variables
pandas>=2.0.0        # Data handling
plotly>=5.18.0       # Charts (Streamlit UI only)
```

---

## 🛠️ Common Errors

**`ModuleNotFoundError: No module named 'groq'`**
```bash
pip install -r requirements.txt
```

**`GROQ_API_KEY not found`**
- Rename `.env.example` to `.env`
- Make sure your key starts with `gsk_`
- Never commit `.env` to git

**`Connection refused` on the HTML frontend**
- Make sure `uvicorn main:app --reload` is running in Terminal 1
- Backend must be on port 8000

**Port already in use**
```bash
python -m uvicorn main:app --reload --port 8001
# Then update API = 'http://localhost:8001' in wealthmind-ui.html
```

**`plotly` not found (Streamlit only)**
```bash
pip install plotly
```

---

## 🗂️ Environment Variables

```bash
# .env
GROQ_API_KEY=gsk_your-groq-api-key-here
```

Get your free key at [console.groq.com](https://console.groq.com) — no credit card required.

> ⚠️ **Never commit your `.env` file to GitHub.** Add it to `.gitignore` immediately.

---

## 📺 Full Hiring Trilogy

This project is part of the ChethanAI Chronicles series:

| Episode | Project | Link |
|---------|---------|------|
| Ep 1 | AI Resume Optimizer | [Watch](https://youtube.com/@chethanaichronicles) |
| Ep 2 | AI HR Screener | [Watch](https://youtube.com/@chethanaichronicles) |
| Ep 3 | AI Mock Interview Coach | [Watch](https://youtube.com/@chethanaichronicles) |
| **Ep 4** | **AI Salary Negotiator** | **Coming soon** |
| Bonus | **AI Personal Finance Advisor** | **This project** |

---

## ⚠️ Disclaimer

This tool is for **educational purposes only**.

- Not SEBI-registered financial advice
- Not a substitute for a qualified fee-only financial advisor
- Market return estimates (12% equity, 7% debt) are historical averages — not guarantees
- Always consult a SEBI-registered investment advisor before making financial decisions

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 🙌 Support

If this saved you money or helped you understand your finances better:

- ⭐ Star this repo
- 📺 Subscribe to [ChethanAI Chronicles](https://youtube.com/@chethanaichronicles)
- 🔗 Share with someone who needs to hear about the RM Reality Check

---

<div align="center">
  <strong>Built with Python · Groq · FastAPI · Chart.js</strong><br>
  <sub>by <a href="https://youtube.com/@chethanaichronicles">ChethanAI Chronicles</a> — IIT M.Tech · Bangalore</sub>
</div>
