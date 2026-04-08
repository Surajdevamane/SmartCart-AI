# 🛒 SmartCart AI — AI-Powered Queue-less Retail Checkout

<div align="center">

![SmartCart AI](https://img.shields.io/badge/SmartCart-AI%20Powered-0C831F?style=for-the-badge&logo=robot&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![Flask](https://img.shields.io/badge/Flask-Backend-000000?style=for-the-badge&logo=flask&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-Database-47A248?style=for-the-badge&logo=mongodb&logoColor=white)

> **Built for Meta Hackathon × Scaler 2026**
> 
> *Eliminating retail checkout queues using Machine Learning, Reinforcement Learning, and real-time AI fraud detection.*

</div>

---

## 📌 Table of Contents

1. [Problem Statement](#-problem-statement)
2. [What is SmartCart AI?](#-what-is-smartcart-ai)
3. [Key Features](#-key-features)
4. [System Architecture](#️-system-architecture)
5. [How the AI Works](#-how-the-ai-works)
6. [Tech Stack](#️-tech-stack)
7. [Project Structure](#-project-structure)
8. [Prerequisites](#-prerequisites)
9. [How to Run the Project](#-how-to-run-the-project)
10. [Using the Application](#-using-the-application)
11. [API Reference](#-api-reference)
12. [Testing Fraud Detection](#-testing-fraud-detection)
13. [Demo Credentials](#-demo-credentials)

---

## 🎯 Problem Statement

Every day, millions of customers waste valuable time standing in long checkout queues at supermarkets and retail stores. This creates:

- ❌ **Customer frustration** — wasted time waiting in queues
- ❌ **Business losses** — customers abandon purchases due to long lines
- ❌ **Inefficiency** — manual cashier-based systems are slow and error-prone
- ❌ **Fraud risk** — manual checking misses theft and price tampering

**SmartCart AI solves this with a fully autonomous, queue-less self-checkout system** — customers scan items on their phone, pay digitally, and a real-time AI pipeline decides whether they can walk out directly or need a quick verification check. **No cashier. No queue. No wait.**

---

## 💡 What is SmartCart AI?

SmartCart AI is a **full-stack web application** that simulates a smart retail checkout experience. It combines:

1. **Self-Service Shopping** — Browse 90+ products, add them to cart, and checkout from your phone
2. **AI Fraud Detection** — Machine learning model analyzes every transaction for suspicious patterns
3. **AI Explainability (XAI)** — The system tells you *why* a transaction was flagged, not just *that* it was flagged
4. **Reinforcement Learning Agent** — Makes the final exit decision (allow or verify) based on risk assessment
5. **QR Code Receipts** — Generates a scannable receipt at checkout for exit gate verification
6. **Real-time Analytics** — Track your transactions, fraud rates, and spending patterns

This is a **prototype retail system** that demonstrates how AI can make shopping faster, smarter, and more secure.

---

## ✨ Key Features

| Feature | Description |
|---------|-------------|
| 🔐 **JWT Authentication** | Secure login/signup system with 30-day token-based sessions |
| 🛒 **90+ Product Catalog** | 10 product categories with real product names, prices, and images |
| 🤖 **ML Fraud Detection** | Logistic Regression model trained on 2,000 synthetic transactions |
| 🧠 **XAI Explainability** | Human-readable explanations for every fraud decision |
| 🎮 **RL Exit Decisions** | Q-Learning agent decides allow/flag with trust score + Q-values displayed |
| 📱 **QR Code Receipts** | Auto-generated QR code per transaction for exit gate scanning |
| ⏱️ **Real Session Timer** | Tracks actual shopping duration to feed into fraud model |
| 🎯 **Fraud Simulator** | One-click demo buttons for 4 different fraud scenarios |
| 📊 **Analytics Dashboard** | Order history, total spend, fraud rate, and average cart value |
| 🚀 **Demo Mode** | Pre-created demo account for instant exploration — no sign-up needed |
| 🌙 **Dark Mode UI** | Premium glassmorphism design with animated components |
| 📱 **Mobile Responsive** | Fully functional on all screen sizes |

---

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                        USER'S BROWSER                               │
│                                                                     │
│   React 19 + Vite Frontend (http://localhost:5173)                  │
│   ┌─────────────┬────────────┬───────────┬────────────┬──────────┐  │
│   │  Auth Page  │  Products  │   Cart    │  Receipt   │Analytics │  │
│   │  (Login /   │  Catalog   │  + Pay    │ (QR + AI)  │Dashboard │  │
│   │  Sign Up)   │  (Shop)    │  Button   │            │          │  │
│   └─────────────┴────────────┴───────────┴────────────┴──────────┘  │
└────────────────────────────┬────────────────────────────────────────┘
                             │ HTTP REST API (/api/*)
                             │ JWT Bearer Token in Headers
                             ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   Flask Backend (http://localhost:5000)              │
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐   │
│  │                      API Endpoints                           │   │
│  │  /auth/signup  /auth/login  /products  /cart  /checkout      │   │
│  │  /fraud_check  /rl_decision  /verify_exit  /analytics        │   │
│  └──────────────┬────────────────────────────────────────────┬──┘   │
│                 │                                            │       │
│  ┌──────────────▼───────────────┐  ┌─────────────────────▼──────┐  │
│  │      Fraud Detector (ML)     │  │    RL Agent (Q-Learning)    │  │
│  │  Logistic Regression Model   │  │  27-state Q-table           │  │
│  │  Trained on 2,000 samples    │  │  Trained over 10,000 eps    │  │
│  │  Features: items, amount,    │  │  Actions: allow / flag      │  │
│  │  time_spent                  │  │  Output: trust score,       │  │
│  │  Output: fraud_score (0-1)   │  │  Q-values, confidence       │  │
│  │  + XAI explanation           │  │                             │  │
│  └──────────────────────────────┘  └─────────────────────────────┘  │
│                                                                     │
│  ┌──────────────────────────┐  ┌──────────────────────────────────┐ │
│  │    QR Code Generator     │  │         MongoDB Database         │ │
│  │  Python qrcode library   │  │  Collections:                    │ │
│  │  Base64 PNG output       │  │  • users (auth + profiles)       │ │
│  │                          │  │  • carts (per-user shopping)     │ │
│  └──────────────────────────┘  │  • transactions (receipts + AI)  │ │
│                                └──────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

### Data Flow — What happens when you checkout:

```
User clicks "Pay"
       │
       ▼
Frontend sends cart + real time_spent → POST /api/checkout
       │
       ▼
Backend computes time_spent (realistic floor to prevent false fraud flags)
       │
       ▼
FraudDetector.explain(items, total, time_spent)
  → Logistic Regression predicts fraud_score (0–1)
  → XAI engine generates human-readable reasons
       │
       ▼
RLAgent.decide(items, time_spent, fraud_score)
  → Discretizes state into 3×3×3 table
  → Q-table lookup → action (allow_exit / flag_for_check)
  → Computes trust_score (0–100) and confidence
       │
       ▼
QR Code generated (base64 PNG embedded in response)
       │
       ▼
Transaction saved to MongoDB
       │
       ▼
Receipt displayed with: QR, fraud score, trust gauge, XAI explanation, RL decision
```

---

## 🤖 How the AI Works

### 1. 🔍 Fraud Detection — Machine Learning with Explainability

**Model:** Logistic Regression (scikit-learn)  
**Training Data:** 2,000 synthetic retail transactions (auto-generated on first run)  
**Training Accuracy:** ~95%+

#### Input Features:

| Feature | Description | Example |
|---------|-------------|---------|
| `number_of_items` | Total items scanned in the cart | 8 items |
| `total_amount` | Total transaction value in ₹ | ₹650 |
| `time_spent` | Real shopping duration in minutes | 18 minutes |

#### 3 Fraud Patterns the Model is Trained to Detect:

| Pattern | How it's Detected | Real Example |
|---------|-------------------|--------------|
| 💰 **Price Tampering** | Very few items (1–4) but extremely high total | 2 items scanned but total is ₹4,500 — barcode swapped |
| 📦 **Missed Scans** | Many items (15+) but suspiciously low total | 28 items but only ₹120 total — not all items scanned |
| ⚡ **Speed Run** | 20+ items but completed in under 90 seconds | Customer scanned 20 items in 60 seconds — impossible normally |

#### Synthetic Training Data Generation:

```python
# Normal Transactions (80% of data)
# Group A: Typical grocery run — 1-15 items, ₹30-180/item, 2-40 min
# Group B: Bigger basket — 10-35 items, ₹25-150/item, 5-60 min

# Fraudulent Transactions (20% of data)
# Pattern A: Price tampering — 1-3 items, ₹400-1200/item, 1-10 min
# Pattern B: Missed scans — 18-55 items, ₹1-10/item, 2-12 min
# Pattern C: Speed run — 20-50 items, normal prices, 0.3-1.5 min
```

#### AI Explainability (XAI):

At checkout, the system doesn't just say "fraud detected" — it explains **why**:

```
🔴 High amount detected for very few items — possible price tampering
🔴 Too many items for the amount paid — possible missed scans
🔴 Cart completed suspiciously fast — possible automated/fraudulent scan
🟡 Unusually high average item value
✅ Normal shopping pattern — transaction looks legitimate
```

The fraud score output (0.0 to 1.0) is shown as a percentage on the receipt.

---

### 2. 🎮 Reinforcement Learning — Exit Decision Agent

**Algorithm:** Q-Learning (tabular, not deep RL)  
**Training:** 10,000 simulation episodes → Q-table saved to `q_table.pkl`

#### State Space (3 × 3 × 3 = 27 Discrete States):

| Dimension | Low | Medium | High |
|-----------|-----|--------|------|
| Items | 1–5 | 6–15 | 16+ |
| Time Spent | < 5 min | 5–30 min | > 30 min |
| Fraud Score | < 0.3 | 0.3–0.6 | > 0.6 |

#### Actions:

| Action | Code | Meaning |
|--------|------|---------|
| 0 | `allow_exit` | Customer is cleared to exit directly |
| 1 | `flag_for_check` | Customer is sent to verification counter |

#### Reward Function:

| Scenario | Reward | Reasoning |
|----------|--------|-----------|
| Not fraud → Allow | **+10** | Correct decision, good customer experience |
| Fraud → Flag | **+5** | Correct decision, caught the fraud |
| Not fraud → Flag | **-5** | Wrong decision, bad customer experience |
| Fraud → Allow | **-20** ⚠️ | Worst case — fraud escaped detection |

> The asymmetric reward (missing fraud = -20 vs. false flag = -5) teaches the agent to be **cautious** — it's much worse to let a fraudster go than to inconvenience a legitimate customer.

#### RL Agent Output (shown on every receipt):

```json
{
  "action": "allow_exit",
  "action_label": "Allow Exit",
  "q_values": {
    "allow_exit": 8.45,
    "flag_for_check": -2.30
  },
  "trust_score": 82,
  "confidence": 10.75
}
```

The Q-values are shown on the receipt UI so judges can see exactly how the agent made its decision.

---

## 🛠️ Tech Stack

| Layer | Technology | Version | Purpose |
|-------|------------|---------|---------|
| **Frontend** | React | 19.x | UI components and state management |
| **Build Tool** | Vite | 6.x | Fast dev server + API proxy |
| **Styling** | Vanilla CSS | — | Custom dark-mode design system |
| **Backend** | Python Flask | Latest | REST API server |
| **CORS** | Flask-CORS | Latest | Cross-origin request handling |
| **Database** | MongoDB | 6.0+ | User data, carts, transactions |
| **ODM** | PyMongo | Latest | Python ↔ MongoDB communication |
| **Authentication** | PyJWT + bcrypt | Latest | Secure JWT-based auth |
| **ML Model** | scikit-learn | Latest | Logistic Regression fraud detector |
| **Data** | NumPy + Pandas | Latest | Synthetic data generation + processing |
| **QR Codes** | qrcode + Pillow | Latest | Receipt QR generation (base64) |

---

## 📁 Project Structure

```
SmartCart AI/
│
├── 📄 README.md                   ← You are here
│
├── backend/                       ← Python Flask Application
│   ├── app.py                     ← Main server: all API routes, product catalog
│   ├── requirements.txt           ← Python package dependencies
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── fraud_model.py         ← Fraud Detector (Logistic Regression + XAI)
│   │   ├── rl_agent.py            ← RL Agent (Q-Learning for exit decisions)
│   │   └── q_table.pkl            ← Saved trained Q-table (auto-generated)
│   │
│   ├── utils/
│   │   ├── __init__.py
│   │   └── qr_generator.py        ← QR code generator (returns base64 PNG)
│   │
│   └── data/
│       └── dataset.csv            ← Auto-generated training dataset
│
├── frontend/                      ← React + Vite Application
│   ├── index.html                 ← HTML entry point
│   ├── package.json               ← Node.js dependencies and scripts
│   ├── vite.config.js             ← Vite config (proxies /api/* → Flask)
│   │
│   └── src/
│       ├── main.jsx               ← React 19 app entry point
│       ├── App.jsx                ← All pages & components (single-file SPA)
│       ├── index.css              ← Complete design system (dark mode, glassmorphism)
│       └── App.css                ← Additional component styles
│
└── database/
    └── transactions.db            ← SQLite backup (MongoDB is primary)
```

### Key Files Explained:

| File | What it does |
|------|--------------|
| `backend/app.py` | The entire Flask server — 647 lines containing all API endpoints, product catalog (93 products), JWT middleware, fraud logic, and MongoDB operations |
| `backend/models/fraud_model.py` | Trains Logistic Regression on 2,000 synthetic samples at startup. Also contains the XAI rule-based explainer |
| `backend/models/rl_agent.py` | Q-Learning agent with 27 states, 2 actions, trained over 10,000 episodes. Saves/loads Q-table from disk |
| `backend/utils/qr_generator.py` | Creates a QR code from transaction data and returns it as a base64-encoded PNG string |
| `frontend/src/App.jsx` | ~1,062-line single-file React app — contains all pages (Auth, Shop, Cart, Receipt, Verify, Simulator, Analytics) as components |
| `frontend/src/index.css` | The design system — CSS variables, dark theme, glassmorphism effects, animations, responsive grid |
| `frontend/vite.config.js` | Vite proxy config that forwards all `/api/*` requests to `http://localhost:5000` |

---

## ⚙️ Prerequisites

Before running the project, make sure the following are installed on your machine:

| Tool | Minimum Version | How to Check | Download Link |
|------|----------------|--------------|---------------|
| **Python** | 3.10+ | `python --version` | [python.org](https://www.python.org/downloads/) |
| **pip** | Latest | `pip --version` | Comes with Python |
| **Node.js** | 18+ | `node --version` | [nodejs.org](https://nodejs.org/) |
| **npm** | 9+ | `npm --version` | Comes with Node.js |
| **MongoDB** | 6.0+ | `mongod --version` | [mongodb.com/try/download/community](https://www.mongodb.com/try/download/community) |

> **Note for Windows users:** After installing MongoDB, you may need to create the data directory:
> ```cmd
> mkdir C:\data\db
> ```

---

## 🚀 How to Run the Project

Follow these steps **in order** to get SmartCart AI running on your machine.

---

### Step 1 — Start MongoDB

MongoDB must be running before you start the backend.

**Windows:**
```powershell
# If MongoDB is installed as a Windows service:
net start MongoDB

# OR run it manually (open a new terminal):
mongod --dbpath "C:\data\db"
```

**macOS (Homebrew):**
```bash
brew services start mongodb-community
```

**Linux (Ubuntu/Debian):**
```bash
sudo systemctl start mongod
# Check status:
sudo systemctl status mongod
```

> ✅ You should see MongoDB running on port **27017**. If MongoDB is not installed, download from [mongodb.com](https://www.mongodb.com/try/download/community).

---

### Step 2 — Set Up and Run the Backend

Open a **new terminal** and navigate to the backend folder:

```bash
cd "SmartCart AI/backend"
```

Install Python dependencies:

```bash
pip install -r requirements.txt
```

Run the Flask server:

```bash
python app.py
```

**Expected Output on First Run:**
```
==================================================
  SmartCart AI v2 — Initializing...
==================================================
[MongoDB] Connected successfully!
[FraudDetector] Trained on 2000 samples (400 fraud)
[FraudDetector] Training accuracy: 97.4%
[RLAgent] Loaded pre-trained Q-table
[Demo] Demo user created: demo@smartcart.ai / demo123
==================================================
  All systems ready!
==================================================
 * Running on http://127.0.0.1:5000
```

The Flask backend is now running at **http://localhost:5000**

> 💡 On subsequent runs, the Q-table is loaded from disk (`q_table.pkl`) — no retraining needed.

---

### Step 3 — Set Up and Run the Frontend

Open **another new terminal** and navigate to the frontend folder:

```bash
cd "SmartCart AI/frontend"
```

Install Node.js dependencies:

```bash
npm install
```

Start the Vite development server:

```bash
npm run dev
```

**Expected Output:**
```
  VITE v6.x.x  ready in 300ms

  ➜  Local:   http://localhost:5173/
  ➜  Network: http://192.168.x.x:5173/
```

The React frontend is now running at **http://localhost:5173**

---

### Step 4 — Open in Browser

Open your browser and go to:

```
http://localhost:5173
```

You will see the SmartCart AI login page.

> 🚀 **Quick Start:** Use the demo credentials below to skip registration and explore immediately!

---

### Summary — All 3 Services

| Service | URL | Status Check |
|---------|-----|-------------|
| MongoDB | `localhost:27017` | `net start MongoDB` or `mongod` running |
| Flask Backend | `http://localhost:5000` | Visit [http://localhost:5000/api/products](http://localhost:5000/api/products) |
| React Frontend | `http://localhost:5173` | Main app UI |

---

## 🎮 Using the Application

### Demo Credentials (Quick Login)

```
Email:    demo@smartcart.ai
Password: demo123
```

This account is auto-created by the backend on first startup. No registration needed.

---

### Complete User Journey — Step by Step

#### 1. 🔐 Login / Sign Up
- Visit **http://localhost:5173**
- Enter demo credentials (above) **or** click "Sign up" to create a new account
- After login, you are taken to the **Product Catalog**

#### 2. 🛒 Browse & Add Products
- Browse **93 products** across **10 categories**: Fruits, Vegetables, Dairy & Eggs, Bakery, Meat & Seafood, Beverages, Snacks, Pantry, Frozen, Spices, Personal Care, Household
- Use the **category pills** at the top to filter by category
- Use the **search bar** to find specific products
- Click **"ADD"** on any product card — it turns to **"✓ Added"** with animation
- The cart icon in the top bar shows the live item count

#### 3. 🧾 View Cart
- Click the cart icon or navigate to the Cart tab
- See all items with quantities and prices
- Adjust quantities with **+/−** buttons
- Remove items with **✕**
- See the bill breakdown: Item Total + Platform Fee (₹5) = Grand Total
- Click **"Pay ₹XXX"** to checkout

#### 4. 🤖 AI Processing (Checkout)
- An animated overlay shows the AI pipeline running:
  1. ⏳ Validating cart...
  2. ⏳ Running fraud detection...
  3. ⏳ RL agent deciding...
  4. ⏳ Generating receipt...
  5. ✅ Complete!
- The real session timer (how long you've been shopping) is sent to the fraud model

#### 5. 📄 AI Receipt
The receipt page shows:
- ✅ **Payment confirmation** with Transaction ID (e.g., `SC-A1B2C3D4`)
- 📱 **QR Code** — show this at the exit gate (for simulation)
- 🛒 **Itemized bill** with quantities and amounts
- 🤖 **AI Security Analysis:**
  - **Fraud Risk %** — the ML model's fraud probability
  - **Trust Score** — the RL agent's trust level (0–100)
  - **Confidence** — how certain the RL agent is
  - **XAI Explanation** — human-readable reasons for the decision
  - **RL Decision** — ✅ Allow Exit or 🚨 Verification Required
  - **Q-Values** displayed — `Q(allow)=8.45` `Q(flag)=-2.30`

#### 6. 🚪 Exit Verification
- Click **"Verify and Exit"** on the receipt
- Or navigate to the **Verify** tab and enter any Transaction ID
- The system looks up the transaction and shows the exit decision

#### 7. 🎯 Fraud Simulator
- Go to the **Simulator** tab
- Click any scenario button to see the AI in real time:
  - **✅ Normal Shopping** — 8 items, ₹650, 18 minutes → Low fraud risk
  - **💰 Price Tampering** — 2 items, ₹4,500, 2 minutes → High fraud risk
  - **📦 Missed Scans** — 28 items, ₹120, 4 minutes → High fraud risk
  - **⚡ Speed Run** — 20 items, ₹3,000, 1 minute → Medium-High fraud risk

#### 8. 📊 Analytics Dashboard
- Go to the **Analytics** tab
- See your shopping stats:
  - Total orders placed
  - Total money spent
  - Average cart value
  - % of transactions flagged by AI
- View a table of your 10 most recent transactions with fraud scores

---

## 🔗 API Reference

All endpoints are served from `http://localhost:5000`. The frontend proxies `/api/*` to Flask automatically.

### Authentication Endpoints

| Method | Endpoint | Auth Required | Request Body | Response |
|--------|----------|---------------|-------------|----------|
| `POST` | `/api/auth/signup` | ❌ No | `{name, email, password, phone}` | `{token, user}` |
| `POST` | `/api/auth/login` | ❌ No | `{email, password}` | `{token, user}` |
| `GET` | `/api/auth/me` | ✅ JWT | — | `{user}` |

### Product Endpoints

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| `GET` | `/api/products` | ❌ No | Returns all 93 products with name, price, category, image, weight, rating |

### Cart Endpoints

| Method | Endpoint | Auth Required | Request Body | Description |
|--------|----------|---------------|-------------|-------------|
| `GET` | `/api/cart` | ✅ JWT | — | Get user's current cart with totals |
| `POST` | `/api/add_to_cart` | ✅ JWT | `{product_id, quantity}` | Add item to cart |
| `POST` | `/api/update_cart` | ✅ JWT | `{product_id, quantity}` | Set item quantity (0 = remove) |
| `POST` | `/api/clear_cart` | ✅ JWT | — | Empty the entire cart |

### Checkout & AI Endpoints

| Method | Endpoint | Auth Required | Request Body | Description |
|--------|----------|---------------|-------------|-------------|
| `POST` | `/api/checkout` | ✅ JWT | `{time_spent_seconds}` | Checkout + full AI pipeline → receipt |
| `POST` | `/api/fraud_check` | ❌ No | `{number_of_items, total_amount, time_spent}` | Run fraud model only |
| `POST` | `/api/rl_decision` | ❌ No | `{number_of_items, time_spent, fraud_score}` | Run RL agent only |
| `POST` | `/api/verify_exit` | ❌ No | `{transaction_id}` | Verify transaction at exit gate |

### Analytics Endpoints

| Method | Endpoint | Auth Required | Description |
|--------|----------|---------------|-------------|
| `GET` | `/api/analytics` | ✅ JWT | Returns stats: total orders, revenue, flagged %, avg fraud score, recent transactions |
| `GET` | `/api/orders` | ✅ JWT | Returns last 20 orders with items, totals, fraud scores |

### Authentication Header Format

```
Authorization: Bearer <JWT_TOKEN>
```

---

## 🧪 Testing Fraud Detection

You can test the fraud detection model directly via API using `curl` or Postman.

### Test 1 — Normal Transaction (should give LOW fraud score)
```bash
curl -X POST http://localhost:5000/api/fraud_check \
  -H "Content-Type: application/json" \
  -d '{"number_of_items": 8, "total_amount": 650, "time_spent": 18}'
```
**Expected:** `fraud_score < 0.3`, severity = "Low Risk"

### Test 2 — Price Tampering (should give HIGH fraud score)
```bash
curl -X POST http://localhost:5000/api/fraud_check \
  -H "Content-Type: application/json" \
  -d '{"number_of_items": 2, "total_amount": 4500, "time_spent": 2}'
```
**Expected:** `fraud_score > 0.7`, reason = "High amount detected for very few items"

### Test 3 — Missed Scans (should give HIGH fraud score)
```bash
curl -X POST http://localhost:5000/api/fraud_check \
  -H "Content-Type: application/json" \
  -d '{"number_of_items": 28, "total_amount": 120, "time_spent": 4}'
```
**Expected:** `fraud_score > 0.8`, reason = "Too many items for the amount paid"

### Test 4 — Speed Run (should give MEDIUM-HIGH fraud score)
```bash
curl -X POST http://localhost:5000/api/fraud_check \
  -H "Content-Type: application/json" \
  -d '{"number_of_items": 20, "total_amount": 3000, "time_spent": 1}'
```
**Expected:** `fraud_score > 0.5`, reason = "Cart completed suspiciously fast"

### Sample API Response (fraud_check):
```json
{
  "fraud_score": 0.9234,
  "is_suspicious": true,
  "threshold": 0.5,
  "explanation": {
    "fraud_score": 0.9234,
    "severity": "high",
    "severity_label": "High Risk",
    "reasons": [
      "🔴 High amount detected for very few items — possible price tampering"
    ],
    "flags": ["price_tampering"],
    "summary": "🔴 High amount detected for very few items — possible price tampering",
    "stats": {
      "avg_price_per_item": 2250.0,
      "items": 2,
      "total": 4500,
      "time_minutes": 2
    }
  }
}
```

---

## 🔒 Security & Authentication

- **Password Hashing:** All passwords are hashed using `bcrypt` before storage — never stored as plain text
- **JWT Tokens:** Login returns a signed JWT token valid for 30 days
- **Protected Routes:** Cart, checkout, and analytics endpoints require a valid JWT in the `Authorization` header
- **MongoDB Indexes:** Email field has a unique index to prevent duplicate accounts
- **CORS:** Flask-CORS allows requests only from the frontend dev server

---

## 🗄️ Database Schema

### `users` Collection
```json
{
  "_id": "ObjectId",
  "name": "Demo User",
  "email": "demo@smartcart.ai",
  "password": "<bcrypt hash>",
  "phone": "+91 9000000000",
  "created_at": "2026-04-08T12:00:00",
  "addresses": [],
  "avatar": "https://ui-avatars.com/..."
}
```

### `carts` Collection
```json
{
  "_id": "ObjectId",
  "user_id": "<user ObjectId string>",
  "items": {
    "1": 2,
    "42": 1,
    "63": 3
  }
}
```
*(Key = product ID, Value = quantity)*

### `transactions` Collection
```json
{
  "_id": "ObjectId",
  "user_id": "<user ObjectId string>",
  "user_name": "Demo User",
  "user_email": "demo@smartcart.ai",
  "transaction_id": "SC-A1B2C3D4",
  "items": [
    {"name": "Organic Bananas", "quantity": 2, "price": 35, "item_total": 70, "image": "..."}
  ],
  "total": 245.0,
  "timestamp": "2026-04-08T12:30:00",
  "time_spent": 18.5,
  "fraud_score": 0.0234,
  "fraud_explanation": { ... },
  "rl_decision": "allow_exit",
  "trust_score": 82,
  "status": "paid"
}
```

---

## 🐛 Troubleshooting

| Problem | Likely Cause | Solution |
|---------|-------------|----------|
| Backend won't start | MongoDB not running | Start MongoDB first (`net start MongoDB`) |
| `ModuleNotFoundError` | Dependencies not installed | Run `pip install -r requirements.txt` |
| Frontend shows blank page | Backend not running | Make sure Flask is on port 5000 |
| Login fails for demo account | First-run skipped MongoDB | Check MongoDB is connected and restart backend |
| `npm install` fails | Wrong Node version | Use Node 18+ (`node --version`) |
| Port 5000 in use | Another process using it | Kill process or change port in `app.py` |
| Port 5173 in use | Another Vite process | Run `npm run dev -- --port 3000` |
| Images not loading | Network/Unsplash issue | Images have emoji fallbacks built in |

---

## 🧑‍💻 Developer Notes

### Adding New Products
Products are defined in `backend/app.py` in the `PRODUCTS` list. Each product needs:
```python
{"id": 94, "name": "New Product", "price": 99, "category": "Snacks",
 "image": "https://...", "weight": "100g", "rating": 4.5}
```

### Retraining the RL Agent
Delete `backend/models/q_table.pkl` and restart the backend — it will retrain from scratch over 10,000 episodes.

### Adjusting Fraud Thresholds
Edit `backend/models/fraud_model.py` in the `explain()` method to change when rules trigger.

### Changing the Port
- **Flask:** Change `app.run(port=5000)` in `backend/app.py`
- **Vite Proxy:** Update `target` in `frontend/vite.config.js`

---

## 📊 Product Catalog Summary

| Category | Count | Price Range |
|----------|-------|-------------|
| 🍎 Fruits | 10 | ₹35 – ₹180 |
| 🥦 Vegetables | 10 | ₹20 – ₹85 |
| 🥛 Dairy & Eggs | 8 | ₹45 – ₹195 |
| 🍞 Bakery | 7 | ₹40 – ₹350 |
| 🍗 Meat & Seafood | 6 | ₹180 – ₹550 |
| 🥤 Beverages | 10 | ₹20 – ₹160 |
| 🍿 Snacks | 10 | ₹40 – ₹320 |
| 🫙 Pantry Staples | 10 | ₹20 – ₹280 |
| 🧊 Frozen Food | 6 | ₹65 – ₹250 |
| 🌶️ Spices | 6 | ₹35 – ₹90 |
| 🧴 Personal Care | 5 | ₹35 – ₹180 |
| 🧹 Household | 5 | ₹65 – ₹120 |
| **Total** | **93** | ₹20 – ₹550 |

---

## 🏆 About This Project

SmartCart AI was built as a **hackathon prototype** for **Meta Hackathon × Scaler 2026** by **Suraj**.

**The core innovation:** Combining two different AI systems (supervised ML for fraud detection + reinforcement learning for decision making) into a single checkout pipeline that is transparent, explainable, and real-time.

**What makes it unique:**
- 🔬 **XAI (Explainable AI)** — not a black box, every decision is explained in plain language
- 🎮 **RL Agent** — uses Q-Learning, shows Q-values live so judges can see the math
- ⏱️ **Real timer** — actual shopping time is tracked and used as a fraud signal
- 🎯 **Live simulator** — demo mode lets judges trigger fraud scenarios in real time
- 📱 **Full-stack** — end-to-end working system, not just a model demo

---

*Built with ❤️ — Making retail checkout intelligent, instant, and fraud-free.*
#   S m a r t C a r t - A I  
 #   S m a r t C a r t - A I  
 