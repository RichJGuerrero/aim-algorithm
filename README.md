# AIM Algorithm — Adaptive Insight Metric  
**v0.2 Core Engine**  
_A role-aware, teamwork-driven performance model for competitive Valorant analysis._

![Python Version](https://img.shields.io/badge/Python-3.10%2B-blue.svg)
![Status](https://img.shields.io/badge/Status-Active-brightgreen.svg)
![Release](https://img.shields.io/badge/Release-v0.2-orange.svg)
![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)

---

## 🎯 What is AIM?

**AIM (Adaptive Insight Metric)** is a statistical engine designed to evaluate and forecast player performance in Valorant using a blend of:

- Role anchors  
- Teamwork signals  
- Trend modeling  
- Volatility analysis  
- RR efficiency estimation  
- Predictive trajectory forecasting  
- Role-specific coaching output  

The goal:  
**Give players a clear, data-driven picture of why they win, why they lose, and how to improve.**

AIM focuses on *impact*, not just kills — measuring the things that actually decide rounds.

---

# 🧠 Core Components

AIM v0.2 contains five major subsystems:

---

## **1. Role Anchors**  
Each Valorant role is defined by a single “anchor metric” — the highest-signal indicator of real impact for that role.

| Role       | Anchor Metric | Meaning |
|------------|--------------|---------|
| Duelist    | FBP (First Blood Participation) | Entry value, map pressure |
| Initiator  | APR (Assists Per Round) | Early impact, utility support |
| Controller | VCS (Vision Control Score) | Smoke value / space denial |
| Sentinel   | EDR⁻¹ (Inverse Early Death Rate) | Staying alive = map control |

---

## **2. Teamwork Vector**

A composite metric blending:

- **KAST** (Kill/Assist/Survival/Trade rate)  
- **Assist Rate**  
- **Spike Action Rate** (plants/defuses)  
- **Post-Plant Win%**  

Utility-heavy players shine here.

---

## **3. Trend Engine**

Tracks:

- RR change over recent matches  
- Positive/negative slope  
- Volatility (consistency)  
- Smoothed expected RR over next few games  

This provides the **RR trajectory** output:
+7.0 RR per match (projected)

---

## **4. Offset Points (0–100)**  
A normalized “impact score” that predicts RR gain/loss potential.

- 0 = actively throwing  
- 50 = neutral  
- 100 = carrying beyond your rank  

Used internally for forecasting.

---

## **5. Coaching Subsystem**

The model produces **structured, human-like coaching notes** based on your strongest and weakest drivers.

Example:
> “You're slightly ahead of the curve — recent RR gains show positive momentum. As a Duelist, look to claim early space without giving away man-advantage.”

---

# 📦 Project Structure

aim_algorithm/
calculator.py -> AIM core math engine
coaching.py -> Text-based coaching system
models.py -> Typed dataclasses for AIM I/O

examples/
run_demo.py -> Quickstart execution script
demo_input.json -> Sample input payload

tests/
test_calculator.py -> Unit sanity tests

pyproject.toml -> Modern Python packaging config
README.md -> Project documentation

---

# 🚀 Quickstart

### 1. Clone the repository
```bash
git clone https://github.com/RichJGuerrero/aim-algorithm.git
cd aim-algorithm

2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate   # Windows

pip install -e .

4. Run the demo
python examples/run_demo.py

🔍 Example Output
=== AIM v0.2 Demo ===
Role: duelist | Agent: Jett | Rank: Ascendant 2

AIM Index:       +0.369
Offset Points:   68.4 / 100
Confidence:      0.48
RR Trajectory:   +7.0 RR / match
Matches to rank: 5.4 (est.)

--- Top Drivers ---
* Consistency: RR volatility: +0.648
* Trend: RR per match: +0.558
* RR bias: +0.413
* Teamwork: KAST: +0.404
* Teamwork: Post-plant: +0.397

🛣 Roadmap
v0.3 — Agent-Specific Insight Layer

Per-agent utility expectations

Ability usage heuristics

Agent role overlaps (Harbor, Astra, Clove, etc.)

v0.4 — OCR Utility Integration

Pull smokes, flashes, damage absorbed, vision control

Automatic buy-phase capture

Local-only, privacy-safe workflow

v0.5 — Session Modeling

Streak detection

Tilt detection

Adaptive confidence weighting

Multi-match momentum analysis

v1.0 — API + Dashboard Release

FastAPI backend

SvelteKit dashboard

Real-time overviews

AIM scorecards

Player timeline analytics

👤 Author

Richard Guerrero
Founder & AI Product Architect
Micro Interactive

📝 License

MIT License
You are free to use, modify, and distribute AIM with attribution.