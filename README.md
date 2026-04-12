---
title: SmartCart AI
emoji: 🛒
colorFrom: green
colorTo: indigo
sdk: docker
app_port: 7860
pinned: true
short_description: AI-powered queue-less retail checkout with fraud detection & RL
---

<div align="center">

# 🛒 SmartCart AI

### Intelligent Queue-less Retail Checkout System

**AI-powered self-checkout prototype with real-time fraud detection, explainable AI, and reinforcement learning exit verification.**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![React](https://img.shields.io/badge/React_19-Frontend-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev)
[![Vite](https://img.shields.io/badge/Vite_6-Bundler-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vite.dev)
[![scikit-learn](https://img.shields.io/badge/scikit--learn-ML-F7931E?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org)
[![Docker](https://img.shields.io/badge/Docker-Deployable-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://docker.com)

---

*Built for **Meta Hackathon × Scaler 2026** — a full-stack AI proof of concept demonstrating how machine learning can eliminate checkout queues while preventing retail fraud in real time.*

</div>

---

## 📋 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [System Architecture](#-system-architecture)
- [AI/ML Implementation](#-aiml-implementation)
- [Tech Stack](#-tech-stack)
- [Project Structure](#-project-structure)
- [Getting Started](#-getting-started)
- [API Reference](#-api-reference)
- [Fraud Simulator](#-fraud-simulator)
- [Deployment](#-deployment)
- [Screenshots](#-screenshots)
- [Troubleshooting](#-troubleshooting)
- [Roadmap](#-roadmap)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🎯 Overview

Traditional retail checkout creates significant friction — long queues, manual verification, and zero fraud visibility. **SmartCart AI** reimagines the checkout experience by combining a modern e-commerce interface with three AI systems working in tandem:

| Problem | SmartCart AI Solution |
|---|---|
| Long checkout queues | Self-service digital cart with instant payment |
| Manual fraud detection | ML model trained on 2,000+ synthetic transactions |
| Binary allow/deny decisions | RL agent with nuanced trust scoring and confidence levels |
| Black-box AI decisions | Explainable AI (XAI) providing human-readable fraud explanations |
| Paper receipts | QR-code digital receipts for automated exit verification |

> **No login required** — the app uses browser-session-based identification, making it frictionless for users and demo-ready for hackathon judges.

---

## ✨ Key Features

### 🛍️ Shopping Experience
- **93-product catalog** across 12 categories (Fruits, Vegetables, Dairy, Bakery, Meat & Seafood, Beverages, Snacks, Pantry, Frozen, Spices, Personal Care, Household)
- Real-time search & category filtering
- Responsive product grid with lazy-loaded images and fallback emoji support
- Session-based cart with quantity controls

### 🤖 AI-Powered Checkout
- **ML Fraud Detection** — Logistic Regression model with 96%+ training accuracy
- **Explainable AI (XAI)** — Returns severity labels, risk reasons, and statistical breakdowns for every transaction
- **RL Exit Decision Agent** — Q-Learning agent trained over 10,000 episodes that outputs `allow_exit` or `flag_for_check` with trust score and confidence
- **QR Receipt Generation** — Unique digital receipt with embedded transaction data for gate-style verification

### 🎯 Fraud Simulator
- **4 pre-built fraud scenarios** for live demo:
  - ✅ Normal Shopping (8 items, ₹650, 18 mins)
  - 💰 Price Tampering (2 items, ₹4,500, 2 mins)
  - 📦 Missed Scans (28 items, ₹120, 4 mins)
  - ⚡ Speed Run (20 items, ₹3,000, 1 min)
- Real-time AI scoring with visual explanations

### 📊 Analytics Dashboard
- Per-session order history and transaction metrics
- Fraud score trends, flagged transaction ratios
- Recent orders table with trust scores

---

## 🏗️ System Architecture

```
┌──────────────────────────────────────────────────────────────┐
│                        CLIENT BROWSER                        │
│                                                              │
│   React 19 (Vite 6)  ──  Vanilla CSS Design System          │
│   Session ID (sessionStorage)  ──  API Helper (fetch)        │
└──────────────────────┬───────────────────────────────────────┘
                       │  /api/*  (Vite proxy → :7860)
                       ▼
┌──────────────────────────────────────────────────────────────┐
│                     FLASK BACKEND (:7860)                     │
│                                                              │
│  ┌─────────────┐  ┌──────────────┐  ┌─────────────────────┐ │
│  │  Products    │  │  Cart (CRUD) │  │  Checkout Pipeline  │ │
│  │  GET /api/   │  │  Session-    │  │                     │ │
│  │  products    │  │  scoped      │  │  1. Cart → Totals   │ │
│  └─────────────┘  └──────────────┘  │  2. Fraud Detector  │ │
│                                      │  3. RL Agent        │ │
│  ┌─────────────────────────────────┐ │  4. QR Generator    │ │
│  │    In-Memory Session Store      │ │  5. Store Tx        │ │
│  │    (carts, transactions)        │ └─────────────────────┘ │
│  │    Thread-safe with Lock        │                         │
│  └─────────────────────────────────┘                         │
│                                                              │
│  ┌────────────────────────────────────────────────────────┐  │
│  │                    AI / ML LAYER                        │  │
│  │                                                        │  │
│  │  FraudDetector          RLAgent          QR Generator   │  │
│  │  ├─ Logistic Reg        ├─ Q-Table       ├─ qrcode     │  │
│  │  ├─ StandardScaler      ├─ ε-greedy      └─ base64     │  │
│  │  ├─ 2000 samples        ├─ 10K episodes      PNG       │  │
│  │  └─ XAI explainer       └─ Trust scorer                │  │
│  └────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────┘
```

### Checkout Flow (Step by Step)

```
User clicks "Pay"
    │
    ▼
┌─ 1. Validate Cart ──────────────────────────────────┐
│  Compute totals, count items, read shopping time     │
└──────────────────────────────────────────────────────┘
    │
    ▼
┌─ 2. Fraud Detection (ML) ───────────────────────────┐
│  Features: [n_items, total_amount, time_spent]       │
│  Output: fraud_score (0–1) + XAI explanation         │
│  Patterns: price tampering, missed scans, speed run  │
└──────────────────────────────────────────────────────┘
    │
    ▼
┌─ 3. RL Exit Decision ───────────────────────────────┐
│  State: discretized (items × time × fraud_score)     │
│  Action: allow_exit OR flag_for_check                │
│  Output: action + trust_score + confidence + Q-vals  │
└──────────────────────────────────────────────────────┘
    │
    ▼
┌─ 4. QR Receipt ─────────────────────────────────────┐
│  Encode transaction_id, total, items, timestamp      │
│  Return base64 PNG for in-browser display            │
└──────────────────────────────────────────────────────┘
    │
    ▼
┌─ 5. Store & Respond ────────────────────────────────┐
│  Save to in-memory transaction log                   │
│  Return full receipt + AI analysis to frontend       │
└──────────────────────────────────────────────────────┘
```

---

## 🧠 AI/ML Implementation

### 1. Fraud Detection — Logistic Regression + XAI

**Model**: `scikit-learn` Logistic Regression with `StandardScaler` normalization

**Training Data**: 2,000 synthetic transactions (80% normal, 20% fraud) generated at startup

| Pattern | Items | Avg Price/Item | Time | Signal |
|---|---|---|---|---|
| **Normal A** | 1–15 | ₹30–180 | 2–40 min | Baseline |
| **Normal B** | 10–35 | ₹25–150 | 5–60 min | Large basket |
| **Price Tampering** | 1–3 | ₹400–1,200 | 1–10 min | 🔴 Very high ₹/item |
| **Missed Scans** | 18–55 | ₹1–10 | 2–12 min | 🔴 Very low ₹/item |
| **Speed Run** | 20–50 | ₹30–150 | 0.3–1.5 min | 🔴 Impossibly fast |

**Explainability (XAI)**: Every prediction includes:
- Severity level (`Low Risk` / `Medium Risk` / `High Risk`)
- Human-readable reason (e.g., *"🔴 Too many items for the amount paid — possible missed scans"*)
- Statistical summary (items, total, avg price/item, time)
- Risk flags (`price_tampering`, `missed_scans`, `speed_run`, etc.)

### 2. Reinforcement Learning — Q-Learning Exit Agent

**State Space** (discretized 3×3×3 = 27 states):

| Dimension | Low (0) | Medium (1) | High (2) |
|---|---|---|---|
| Items | 1–5 | 6–15 | 16+ |
| Time | < 5 min | 5–30 min | > 30 min |
| Fraud Score | < 0.3 | 0.3–0.6 | > 0.6 |

**Action Space**: `allow_exit` (0) / `flag_for_check` (1)

**Reward Function**:

| Scenario | Reward | Rationale |
|---|---|---|
| Correct allow (not fraud → allow) | **+10** | Smooth customer experience |
| Caught fraud (fraud → flag) | **+5** | Loss prevention |
| Unnecessary flag (not fraud → flag) | **-5** | Customer friction |
| Missed fraud (fraud → allow) | **-20** | Revenue loss (highest penalty) |

**Training**: 10,000 ε-greedy episodes with α=0.1, γ=0.95, ε=0.1

**Output**: Action + Trust Score (0–100) + Confidence + Q-values for both actions

### 3. QR Receipt Generator

- Uses `qrcode` library with `Pillow` for image rendering
- Encodes transaction ID, total, item count, timestamp, and payment status
- Returns base64-encoded PNG for direct `<img>` embedding
- Dark navy fill (`#0f172a`) on white background for scanability

---

## 🛠️ Tech Stack

### Frontend
| Technology | Version | Purpose |
|---|---|---|
| React | 19.1 | UI components and state management |
| Vite | 6.3 | Build tool and dev server with HMR |
| Vanilla CSS | — | Custom design system (Blinkit/Zepto-inspired) |
| Poppins + Inter | — | Google Fonts for typography |

### Backend
| Technology | Purpose |
|---|---|
| Python 3.10+ | Core runtime |
| Flask | REST API server |
| Flask-CORS | Cross-origin resource sharing |
| scikit-learn | Logistic Regression fraud model |
| NumPy | Numeric computation |
| pandas | Dataset generation and CSV export |
| qrcode + Pillow | QR code generation |
| Gunicorn | Production WSGI server (Docker) |

### Infrastructure
| Technology | Purpose |
|---|---|
| Docker | Multi-stage containerization |
| Hugging Face Spaces | Cloud deployment platform |

---

## 📁 Project Structure

```
SmartCart-AI/
├── README.md                 ← Project documentation (with HF Spaces metadata)
├── Dockerfile                ← Multi-stage build: Node (React) + Python (Flask)
├── .gitignore
│
├── backend/
│   ├── app.py                ← Main Flask app — API routes + SPA serving
│   ├── requirements.txt      ← Python dependencies
│   ├── data/
│   │   └── dataset.csv       ← Auto-generated synthetic training data (2,000 rows)
│   ├── models/
│   │   ├── __init__.py
│   │   ├── fraud_model.py    ← Logistic Regression + XAI explainer
│   │   ├── rl_agent.py       ← Q-Learning exit decision agent
│   │   └── q_table.pkl       ← Pre-trained Q-table (auto-generated)
│   └── utils/
│       └── qr_generator.py   ← QR code generation (base64 PNG)
│
└── frontend/
    ├── package.json           ← React 19 + Vite 6 dependencies
    ├── vite.config.js         ← Dev server config (proxy → backend :7860)
    ├── index.html             ← Entry HTML
    └── src/
        ├── main.jsx           ← React app entry point
        ├── App.jsx            ← All components (Store, Cart, Receipt, Verify, Simulator, Analytics)
        └── index.css          ← Complete design system (1,600+ lines)
```

---

## 🚀 Getting Started

### Prerequisites

- **Python 3.10+** with pip
- **Node.js 18+** with npm

### 1. Clone the Repository

```bash
git clone https://github.com/Surajdevamane/SmartCart-AI.git
cd SmartCart-AI
```

### 2. Start the Backend

```bash
cd backend
pip install -r requirements.txt
python app.py
```

The backend starts at **`http://localhost:7860`** and automatically:
- Generates 2,000 synthetic transactions for training
- Trains the Logistic Regression fraud model
- Trains (or loads) the Q-Learning agent over 10,000 episodes
- Exports training data to `data/dataset.csv`

You should see:

```
==================================================
  SmartCart AI v3 — Initializing (No-Auth Mode)...
==================================================
[FraudDetector] Trained on 2000 samples (400 fraud)
[FraudDetector] Training accuracy: 96.X%
[RLAgent] Trained over 10000 episodes
[RLAgent] Q-table saved
==================================================
  All systems ready!
==================================================
```

### 3. Start the Frontend (Development)

```bash
cd frontend
npm install
npm run dev
```

The frontend starts at **`http://localhost:5173`** with Vite's dev server. API calls are automatically proxied to the backend on port 7860.

### 4. Open in Browser

Navigate to **`http://localhost:5173`** to start shopping!

---

## 📡 API Reference

**Base URL**: `http://localhost:7860`

All session-scoped endpoints use a `session_id` parameter (automatically managed by the frontend via `sessionStorage`).

### Products

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/products` | Returns all 93 products with id, name, price, category, image, weight, rating |

### Cart

| Method | Endpoint | Body | Description |
|---|---|---|---|
| `GET` | `/api/cart?session_id=X` | — | Get current cart items, total, count |
| `POST` | `/api/add_to_cart` | `{session_id, product_id, quantity}` | Add item to cart |
| `POST` | `/api/update_cart` | `{session_id, product_id, quantity}` | Update quantity (0 to remove) |
| `POST` | `/api/clear_cart` | `{session_id}` | Empty the cart |

### Checkout & AI

| Method | Endpoint | Body | Description |
|---|---|---|---|
| `POST` | `/api/checkout` | `{session_id, time_spent_seconds}` | Full checkout pipeline — returns receipt, QR, fraud analysis, RL decision |
| `POST` | `/api/fraud_check` | `{number_of_items, total_amount, time_spent}` | Standalone fraud scoring with XAI explanation |
| `POST` | `/api/rl_decision` | `{number_of_items, time_spent, fraud_score}` | Standalone RL exit decision |
| `POST` | `/api/verify_exit` | `{transaction_id}` | Verify a transaction for exit clearance |

### Analytics

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/analytics?session_id=X` | Session metrics — order count, revenue, avg cart, flagged % |
| `GET` | `/api/orders?session_id=X` | Recent 20 orders with fraud scores and RL decisions |

### Example: Test Fraud Detection

```bash
curl -X POST http://localhost:7860/api/fraud_check \
  -H "Content-Type: application/json" \
  -d "{\"number_of_items\": 28, \"total_amount\": 120, \"time_spent\": 4}"
```

**Response** (Missed Scans scenario):
```json
{
  "fraud_score": 0.92,
  "is_suspicious": true,
  "threshold": 0.5,
  "explanation": {
    "fraud_score": 0.92,
    "severity": "high",
    "severity_label": "High Risk",
    "reasons": ["🔴 Too many items for the amount paid — possible missed scans"],
    "flags": ["missed_scans"],
    "stats": {"items": 28, "total": 120, "avg_price_per_item": 4.29, "time_minutes": 4}
  }
}
```

### Example: Test RL Decision

```bash
curl -X POST http://localhost:7860/api/rl_decision \
  -H "Content-Type: application/json" \
  -d "{\"number_of_items\": 8, \"time_spent\": 18, \"fraud_score\": 0.1}"
```

**Response**:
```json
{
  "action": "allow_exit",
  "action_label": "Allow Exit",
  "q_values": {"allow_exit": 9.51, "flag_for_check": -4.51},
  "trust_score": 92,
  "confidence": 14.02
}
```

---

## 🎯 Fraud Simulator

The built-in **Fraud Simulator** page allows hackathon judges and reviewers to test the AI models in real time without placing actual orders.

| Scenario | Items | Total | Time | Expected Result |
|---|---|---|---|---|
| ✅ Normal Shopping | 8 | ₹650 | 18 min | Low risk (~1%) → Allow Exit |
| 💰 Price Tampering | 2 | ₹4,500 | 2 min | High risk (~90%+) → Flag |
| 📦 Missed Scans | 28 | ₹120 | 4 min | High risk (~92%+) → Flag |
| ⚡ Speed Run | 20 | ₹3,000 | 1 min | High risk (~85%+) → Flag |

Each scenario shows:
- Fraud score with visual progress bar
- AI Explanation panel with severity badge and risk reasons
- Statistical breakdown (items, total, avg/item, time)

---

## 🐳 Deployment

### Docker (Hugging Face Spaces)

The `Dockerfile` uses a multi-stage build:

1. **Stage 1** — Build React frontend with Node 20
2. **Stage 2** — Serve via Flask/Gunicorn on Python 3.11

```bash
# Build and run locally
docker build -t smartcart-ai .
docker run -p 7860:7860 smartcart-ai
```

### Deploy to Hugging Face Spaces

```bash
# Add remote
git remote add space https://huggingface.co/spaces/Surajdevamane/SmartCart-AI

# Push
git push space main
```

The Space will automatically build and deploy. Access at: `https://surajdevamane-smartcart-ai.hf.space`

### Environment Variables

| Variable | Default | Description |
|---|---|---|
| `PORT` | `7860` | Flask/Gunicorn server port |

---

## 🖼️ Screenshots

### Store Page
- 93 products across 12 categories with search and filtering
- Bestseller badges on highly-rated items
- One-click add to cart with animated feedback

### Cart & Checkout
- Real-time cart management with quantity controls
- Bill summary with platform fee breakdown
- Animated processing overlay showing AI pipeline steps

### AI Receipt
- Payment confirmation with QR code
- Fraud risk score with color-coded severity
- Trust gauge visualization (SVG ring)
- XAI explanation panel with reasons and statistics
- RL decision box with Q-values

### Fraud Simulator
- 4 pre-built scenarios with one-click testing
- Real-time AI scoring with visual fraud score bar
- Full XAI explanation for each scenario

### Analytics Dashboard
- Session-specific order history
- Key metrics: orders, revenue, avg cart value, flagged %
- Recent transactions table with fraud scores and trust levels

---

## 🔧 Troubleshooting

| Issue | Solution |
|---|---|
| **"No products found"** | Backend may not be running. Start `python app.py` in `backend/` and ensure it's on port 7860. |
| **Frontend shows blank page** | Check that `npm run dev` is running in `frontend/` and Vite proxy targets port 7860. |
| **`ModuleNotFoundError`** | Run `pip install -r requirements.txt` in the `backend/` directory. |
| **Port conflict on 7860** | Set `PORT=8080` environment variable before running `python app.py`. |
| **Docker build fails** | Ensure Docker Desktop is running. Check that `frontend/package.json` and `backend/requirements.txt` exist. |
| **Images not loading** | Some Unsplash URLs may be rate-limited. The app has built-in emoji fallbacks for failed images. |

---

## 🗺️ Roadmap

- [ ] Add role-based access and admin dashboard
- [ ] Implement model versioning and A/B testing for fraud thresholds
- [ ] Add persistent database support (MongoDB Atlas / PostgreSQL)
- [ ] Introduce CI/CD pipeline with automated API tests
- [ ] Add real-time WebSocket notifications for flagged transactions
- [ ] Mobile-responsive PWA version
- [ ] Multi-language support

---

## 🤝 Contributing

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** clear, focused changes (`git commit -m 'Add amazing feature'`)
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request with test evidence

---

## 📄 License

This project is open source. Add a `LICENSE` file (e.g., MIT or Apache-2.0) before public distribution.

---

<div align="center">

**Built with ❤️ for Meta Hackathon × Scaler 2026**

*SmartCart AI — Making retail checkout intelligent, secure, and queue-free.*

</div>