import { useState, useEffect, useCallback, useRef } from 'react'
import './index.css'

const API = '/api'

// ============================================================
// Session Timer Hook — tracks REAL shopping duration
// ============================================================
function useSessionTimer() {
  const startRef = useRef(Date.now())
  const getElapsed = () => Math.floor((Date.now() - startRef.current) / 1000) // seconds
  const reset = () => { startRef.current = Date.now() }
  return { getElapsed, reset }
}

// ============================================================
// API Helper — auto-attach JWT token
// ============================================================
function apiCall(endpoint, options = {}) {
  const token = localStorage.getItem('smartcart_token')
  const headers = { 'Content-Type': 'application/json', ...(options.headers || {}) }
  if (token) headers['Authorization'] = `Bearer ${token}`
  return fetch(`${API}${endpoint}`, { ...options, headers })
}

// ============================================================
// Trust Gauge (SVG Ring)
// ============================================================
function TrustGauge({ score }) {
  const r = 36, circ = 2 * Math.PI * r
  const offset = circ - (score / 100) * circ
  const color = score >= 70 ? '#16a34a' : score >= 40 ? '#f59e0b' : '#dc2626'
  return (
    <div className="trust-gauge">
      <svg viewBox="0 0 100 100">
        <circle className="trust-gauge-bg" cx="50" cy="50" r={r} />
        <circle className="trust-gauge-fill" cx="50" cy="50" r={r}
          stroke={color} strokeDasharray={circ} strokeDashoffset={offset} />
      </svg>
      <div className="trust-gauge-val">
        <span className="trust-gauge-num" style={{ color }}>{score}</span>
        <span className="trust-gauge-lbl">Trust</span>
      </div>
    </div>
  )
}

// ============================================================
// Toast
// ============================================================
function Toast({ msg, visible }) {
  return <div className={`toast ${visible ? 'show' : ''}`}>✓ {msg}</div>
}

// ============================================================
// Processing Overlay
// ============================================================
function ProcessingOverlay({ steps }) {
  return (
    <div className="processing-overlay">
      <div className="processing-box">
        <div className="processing-spinner" />
        <div className="processing-title">Processing your order</div>
        <div className="processing-sub">SmartCart AI is analyzing your transaction...</div>
        <div className="processing-steps">
          {steps.map((s, i) => (
            <div key={i} className={`step-row ${s.status}`}>
              <span>{s.status === 'done' ? '✅' : s.status === 'active' ? '⏳' : '○'}</span>
              {s.label}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

// ============================================================
// AUTH PAGES — Login / Signup + Demo Mode
// ============================================================
function AuthPage({ onLogin }) {
  const [isLogin, setIsLogin] = useState(true)
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [phone, setPhone] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)
  const [demoLoading, setDemoLoading] = useState(false)

  const doLogin = async (emailVal, passwordVal) => {
    const res = await fetch(`${API}/auth/login`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ email: emailVal, password: passwordVal })
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.error || 'Login failed')
    localStorage.setItem('smartcart_token', data.token)
    localStorage.setItem('smartcart_user', JSON.stringify(data.user))
    onLogin(data.user, data.token)
  }

  const handleDemoLogin = async () => {
    setDemoLoading(true)
    setError('')
    try {
      await doLogin('demo@smartcart.ai', 'demo123')
    } catch (err) {
      setError('Demo login failed — make sure the backend is running.')
    }
    setDemoLoading(false)
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setLoading(true)
    const endpoint = isLogin ? '/auth/login' : '/auth/signup'
    const body = isLogin
      ? { email, password }
      : { name, email, password, phone }
    try {
      const res = await fetch(`${API}${endpoint}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body)
      })
      const data = await res.json()
      if (!res.ok) {
        setError(data.error || 'Something went wrong')
      } else {
        localStorage.setItem('smartcart_token', data.token)
        localStorage.setItem('smartcart_user', JSON.stringify(data.user))
        onLogin(data.user, data.token)
      }
    } catch {
      setError('Cannot connect to server. Make sure the backend is running.')
    }
    setLoading(false)
  }

  return (
    <div className="auth-page">
      <div className="auth-container">
        <div className="auth-logo">
          <div className="auth-logo-icon">🛒</div>
          <h1>SmartCart AI</h1>
          <p>AI-Powered Queue-less Retail Checkout</p>
        </div>

        {/* Demo Mode Banner */}
        {/* <div className="demo-banner">
          <div className="demo-banner-title">🎯 Hackathon Demo</div>
          <div className="demo-banner-sub">Skip registration and explore instantly</div>
          <button
            className="btn-demo-login"
            onClick={handleDemoLogin}
            disabled={demoLoading}
          >
            {demoLoading ? '⏳ Logging in...' : '🚀 Try Demo — No Sign Up Needed'}
          </button>
        </div> */}

        {/* <div className="auth-divider"><span>or sign in with your account</span></div> */}

        <div className="auth-card">
          <h2>{isLogin ? 'Welcome back!' : 'Create your account'}</h2>
          <p className="auth-subtitle">
            {isLogin ? 'Login to continue shopping' : 'Join SmartCart for smart shopping'}
          </p>

          {error && <div className="form-error">{error}</div>}

          <form onSubmit={handleSubmit}>
            {!isLogin && (
              <div className="form-group">
                <label className="form-label">Full Name</label>
                <input className="form-input" type="text" placeholder="John Doe"
                  value={name} onChange={e => setName(e.target.value)} required />
              </div>
            )}
            <div className="form-group">
              <label className="form-label">Email Address</label>
              <input className="form-input" type="email" placeholder="you@example.com"
                value={email} onChange={e => setEmail(e.target.value)} required />
            </div>
            <div className="form-group">
              <label className="form-label">Password</label>
              <input className="form-input" type="password" placeholder="Min 6 characters"
                value={password} onChange={e => setPassword(e.target.value)} required minLength={6} />
            </div>
            {!isLogin && (
              <div className="form-group">
                <label className="form-label">Phone Number (Optional)</label>
                <input className="form-input" type="tel" placeholder="+91 9876543210"
                  value={phone} onChange={e => setPhone(e.target.value)} />
              </div>
            )}
            <button className="btn btn-primary btn-block btn-lg" type="submit" disabled={loading}>
              {loading ? 'Please wait...' : isLogin ? 'Login' : 'Create Account'}
            </button>
          </form>

          <div className="auth-switch">
            {isLogin ? "Don't have an account? " : 'Already have an account? '}
            <button onClick={() => { setIsLogin(!isLogin); setError('') }}>
              {isLogin ? 'Sign up' : 'Login'}
            </button>
          </div>
        </div>
      </div>
    </div>
  )
}

// ============================================================
// PRODUCT LIST — Clean E-commerce Grid
// ============================================================
function ProductList({ products, onAdd, searchQuery, setSearchQuery }) {
  const [cat, setCat] = useState('All')
  const [addedIds, setAddedIds] = useState(new Set())

  const categories = ['All', ...new Set(products.map(p => p.category))]

  let filtered = cat === 'All' ? products : products.filter(p => p.category === cat)
  if (searchQuery) {
    const q = searchQuery.toLowerCase()
    filtered = filtered.filter(p => p.name.toLowerCase().includes(q) || p.category.toLowerCase().includes(q))
  }

  const handleAdd = (id) => {
    onAdd(id)
    setAddedIds(prev => new Set(prev).add(id))
    setTimeout(() => setAddedIds(prev => { const s = new Set(prev); s.delete(id); return s }), 900)
  }

  return (
    <div>
      {/* Categories */}
      <div className="categories-bar">
        {categories.map(c => (
          <button key={c} className={`category-pill ${cat === c ? 'active' : ''}`}
            onClick={() => setCat(c)}>
            {c}
          </button>
        ))}
      </div>

      <div className="products-section-title">
        {cat === 'All' ? 'All Products' : cat}
        <span style={{ fontWeight: 400, color: '#9ca3af', fontSize: '0.85rem', marginLeft: 8 }}>
          ({filtered.length} items)
        </span>
      </div>

      {/* Product Grid */}
      <div className="products-grid">
        {filtered.map(p => (
          <div className="product-card" key={p.id}>
            <div className="product-img-wrap">
              <img
                src={p.image}
                alt={p.name}
                loading="lazy"
                onError={e => { e.target.style.display = 'none'; e.target.nextSibling && (e.target.nextSibling.style.display = 'flex') }}
              />
              <div className="product-img-fallback" style={{ display: 'none' }}>{
                p.category === 'Fruits' ? '🍎' :
                  p.category === 'Vegetables' ? '🥦' :
                    p.category === 'Dairy & Eggs' ? '🥛' :
                      p.category === 'Bakery' ? '🍞' :
                        p.category === 'Meat & Seafood' ? '🍗' :
                          p.category === 'Beverages' ? '🥤' :
                            p.category === 'Snacks' ? '🍿' :
                              p.category === 'Pantry' ? '🫙' :
                                p.category === 'Frozen' ? '🧊' :
                                  p.category === 'Spices' ? '🌶️' :
                                    p.category === 'Personal Care' ? '🧴' :
                                      p.category === 'Household' ? '🧹' : '📦'
              }</div>
              {p.rating >= 4.7 && <span className="product-tag">Bestseller</span>}
            </div>
            <div className="product-card-body">
              <div className="product-delivery">
                {/* <span className="dot">⚡</span> 10 min delivery */}
              </div>
              <div className="product-name">{p.name}</div>
              <div className="product-weight">{p.weight}</div>
              <div className="product-bottom">
                <span className="product-price">₹{p.price}</span>
                <button
                  className={`btn-add-cart ${addedIds.has(p.id) ? 'added' : ''}`}
                  onClick={() => handleAdd(p.id)}
                >
                  {addedIds.has(p.id) ? '✓ Added' : 'ADD'}
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {filtered.length === 0 && (
        <div className="empty-state">
          <div className="empty-state-icon">🔍</div>
          <div className="empty-state-title">No products found</div>
          <div className="empty-state-text">Try a different search or category</div>
        </div>
      )}
    </div>
  )
}

// ============================================================
// CART PAGE — Professional Checkout
// ============================================================
function CartPage({ cart, onUpdateQty, onRemove, onClear, onCheckout, isProcessing, goShop }) {
  const total = cart.reduce((s, i) => s + i.item_total, 0)
  const count = cart.reduce((s, i) => s + i.quantity, 0)

  if (!cart.length) {
    return (
      <div className="empty-state">
        <div className="empty-state-icon">🛒</div>
        <div className="empty-state-title">Your cart is empty</div>
        <div className="empty-state-text">Add items from the store to get started</div>
        <button className="btn btn-primary" onClick={goShop}>Browse Store</button>
      </div>
    )
  }

  return (
    <div className="cart-layout">
      <div className="section-card">
        <div className="section-title">Shopping Cart ({count} items)</div>
        {cart.map(item => (
          <div className="cart-item" key={item.id}>
            <img className="cart-item-img" src={item.image} alt={item.name} />
            <div className="cart-item-info">
              <div className="cart-item-name">{item.name}</div>
              <div className="cart-item-weight">{item.weight}</div>
            </div>
            <div className="cart-qty">
              <button onClick={() => onUpdateQty(item.id, item.quantity - 1)}>−</button>
              <span>{item.quantity}</span>
              <button onClick={() => onUpdateQty(item.id, item.quantity + 1)}>+</button>
            </div>
            <div className="cart-item-price">₹{item.item_total}</div>
            <button className="cart-item-remove" onClick={() => onRemove(item.id)}>✕</button>
          </div>
        ))}
        <div style={{ marginTop: 16 }}>
          <button className="btn btn-ghost" onClick={onClear} style={{ fontSize: '0.8rem' }}>
            🗑️ Clear Cart
          </button>
        </div>
      </div>

      <div className="section-card">
        <div className="section-title">Bill Details</div>
        <div className="summary-row">
          <span className="label">Item Total</span>
          <span className="value">₹{total.toFixed(2)}</span>
        </div>
        <div className="summary-row">
          <span className="label">Delivery Fee</span>
          <span className="value" style={{ color: 'var(--success)' }}>FREE</span>
        </div>
        <div className="summary-row">
          <span className="label">Platform Fee</span>
          <span className="value">₹5.00</span>
        </div>
        <hr className="summary-divider" />
        <div className="summary-row summary-total">
          <span className="label">Grand Total</span>
          <span className="value">₹{(total + 5).toFixed(2)}</span>
        </div>
        <button className="pay-btn" onClick={onCheckout} disabled={isProcessing}>
          {isProcessing ? '⏳ Processing...' : `💳 Pay ₹${(total + 5).toFixed(2)}`}
        </button>
        <div style={{ textAlign: 'center', marginTop: 12, fontSize: '0.72rem', color: '#9ca3af' }}>
          🔒 Secure Checkout · 🤖 AI Verified · ⚡ Instant
        </div>
      </div>
    </div>
  )
}

// ============================================================
// FRAUD EXPLANATION PANEL — XAI
// ============================================================
function FraudExplanationPanel({ explanation }) {
  if (!explanation) return null
  const { severity, severity_label, reasons, stats } = explanation
  const colors = { low: '#16a34a', medium: '#f59e0b', high: '#dc2626' }
  const bgColors = { low: 'rgba(22,163,74,0.08)', medium: 'rgba(245,158,11,0.08)', high: 'rgba(220,38,38,0.08)' }
  const color = colors[severity] || '#9ca3af'
  const bg = bgColors[severity] || 'rgba(156,163,175,0.08)'

  return (
    <div className="xai-panel" style={{ borderColor: color, background: bg }}>
      <div className="xai-panel-header">
        <span className="xai-badge" style={{ background: color }}>🧠 AI Explanation</span>
        <span className="xai-severity" style={{ color }}>{severity_label}</span>
      </div>
      <div className="xai-reasons">
        {reasons.map((r, i) => (
          <div key={i} className="xai-reason-item">{r}</div>
        ))}
      </div>
      <div className="xai-stats">
        <div className="xai-stat"><span>Items</span><strong>{stats.items}</strong></div>
        <div className="xai-stat"><span>Total</span><strong>₹{stats.total}</strong></div>
        <div className="xai-stat"><span>Avg/Item</span><strong>₹{stats.avg_price_per_item}</strong></div>
        <div className="xai-stat"><span>Time</span><strong>{stats.time_minutes}m</strong></div>
      </div>
    </div>
  )
}

// ============================================================
// RECEIPT PAGE
// ============================================================
function ReceiptPage({ receipt, onVerify, onNewOrder }) {
  if (!receipt) return null
  const { transaction_id, items, total, timestamp, qr_code, fraud_score, fraud_explanation, rl_decision, time_spent } = receipt
  const isAllowed = rl_decision.action === 'allow_exit'
  const fraudLvl = fraud_score < 0.3 ? 'low' : fraud_score < 0.6 ? 'med' : 'high'

  return (
    <div className="receipt-page">
      <div className="receipt-card">
        <div className="receipt-header">
          <div className="receipt-success-icon">✓</div>
          <div className="receipt-title">Payment Successful</div>
          <div className="receipt-txid">{transaction_id}</div>
          <div className="receipt-date">
            {new Date(timestamp).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })}
          </div>
        </div>

        <div className="qr-section">
          <div className="qr-box"><img src={qr_code} alt="QR Code" /></div>
          <div className="qr-label">Show this QR at the exit gate</div>
        </div>

        <table className="receipt-table">
          <thead>
            <tr>
              <th style={{ textAlign: 'left' }}>Item</th>
              <th style={{ textAlign: 'center' }}>Qty</th>
              <th style={{ textAlign: 'right' }}>Amount</th>
            </tr>
          </thead>
          <tbody>
            {items.map((item, i) => (
              <tr key={i}>
                <td>{item.name}</td>
                <td style={{ textAlign: 'center' }}>{item.quantity}</td>
                <td style={{ textAlign: 'right', fontWeight: 600 }}>₹{item.item_total}</td>
              </tr>
            ))}
            <tr className="total-row">
              <td colSpan={2}>Total</td>
              <td style={{ textAlign: 'right' }}>₹{total}</td>
            </tr>
          </tbody>
        </table>

        {/* AI Analysis */}
        <div className="ai-panel">
          <div className="ai-panel-title">
            <span style={{ background: '#0C831F', color: '#fff', borderRadius: 6, padding: '2px 8px', fontSize: '0.75rem' }}>🤖 AI</span>
            Security Analysis
          </div>

          <div className="ai-metrics-row">
            <div className="ai-metric-card">
              <div className="ai-metric-label">Fraud Risk</div>
              <div className={`ai-metric-value ${fraudLvl}`}>{(fraud_score * 100).toFixed(1)}%</div>
            </div>
            <div className="ai-metric-card">
              <div className="ai-metric-label">Trust Score</div>
              <TrustGauge score={rl_decision.trust_score} />
            </div>
            <div className="ai-metric-card">
              <div className="ai-metric-label">Confidence</div>
              <div className="ai-metric-value" style={{ color: '#3b82f6' }}>{rl_decision.confidence}</div>
              <div style={{ fontSize: '0.7rem', color: '#9ca3af', marginTop: 4 }}>Shop: {time_spent}m</div>
            </div>
          </div>

          {/* XAI Explanation */}
          <FraudExplanationPanel explanation={fraud_explanation} />

          <div className={`decision-box ${isAllowed ? 'allowed' : 'flagged'}`}>
            <div className="decision-icon">{isAllowed ? '✅' : '🚨'}</div>
            <div className="decision-title">{rl_decision.action_label}</div>
            <div className="decision-desc">
              {isAllowed
                ? 'You are cleared to exit. Thank you for shopping!'
                : 'Please visit the verification counter for a quick check.'}
            </div>
            <div className="q-values-row">
              <span className="q-value-tag">Q(allow)={rl_decision.q_values.allow_exit}</span>
              <span className="q-value-tag">Q(flag)={rl_decision.q_values.flag_for_check}</span>
            </div>
          </div>
        </div>

        <div className="receipt-actions">
          <button className="btn btn-primary btn-lg" onClick={() => onVerify(transaction_id)}>
            🚪 Verify and Exit
          </button>
          <button className="btn btn-outline btn-lg" onClick={onNewOrder}>
            🛒 New Order
          </button>
        </div>
      </div>
    </div>
  )
}

// ============================================================
// VERIFY PAGE
// ============================================================
function VerifyPage({ prefillId }) {
  const [txId, setTxId] = useState(prefillId || '')
  const [result, setResult] = useState(null)
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  useEffect(() => { if (prefillId) setTxId(prefillId) }, [prefillId])

  const verify = async () => {
    if (!txId.trim()) return
    setLoading(true); setError(''); setResult(null)
    try {
      const res = await fetch(`${API}/verify_exit`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ transaction_id: txId.trim() })
      })
      const data = await res.json()
      if (!res.ok) setError(data.message || 'Not found')
      else setResult(data)
    } catch { setError('Server error') }
    setLoading(false)
  }

  return (
    <div className="verify-page">
      <div className="verify-icon">🚪</div>
      <h2 style={{ fontFamily: 'var(--font-main)', fontWeight: 700, fontSize: '1.3rem' }}>
        Exit Verification
      </h2>
      <p style={{ color: '#6b7280', fontSize: '0.88rem', marginTop: 4 }}>
        Enter your transaction ID to verify exit clearance
      </p>

      <div className="verify-card">
        <div className="verify-input-row">
          <input className="verify-input" placeholder="e.g. SC-A1B2C3D4"
            value={txId} onChange={e => setTxId(e.target.value.toUpperCase())}
            onKeyDown={e => e.key === 'Enter' && verify()} />
          <button className="btn btn-primary" onClick={verify} disabled={loading}>
            {loading ? '...' : 'Verify'}
          </button>
        </div>

        {error && (
          <div className="verify-result error">
            <div style={{ fontSize: '2rem', marginBottom: 8 }}>❌</div>
            <div style={{ fontWeight: 700 }}>{error}</div>
          </div>
        )}

        {result && (
          <div className={`verify-result ${result.allowed ? 'success' : 'error'}`}>
            <div style={{ fontSize: '2.5rem', marginBottom: 8 }}>{result.allowed ? '✅' : '🚨'}</div>
            <div style={{ fontWeight: 700, fontSize: '1.1rem' }}>{result.decision}</div>
            <div style={{ marginTop: 16, textAlign: 'left' }}>
              {[
                ['Transaction ID', result.transaction_id],
                ['Total', `₹${result.total}`],
                ['Fraud Score', `${(result.fraud_score * 100).toFixed(1)}%`],
                ['Trust Score', `${result.trust_score}/100`],
                ['Decision', result.rl_decision === 'allow_exit' ? '✓ Allowed' : '⚠ Flagged']
              ].map(([l, v], i) => (
                <div key={i} className="verify-detail-row">
                  <span className="label">{l}</span>
                  <span className="value">{v}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  )
}

// ============================================================
// FRAUD SIMULATOR — Live demo tool for hackathon judges
// ============================================================
const FRAUD_SCENARIOS = [
  {
    id: 'normal', label: '✅ Normal Shopping', color: '#16a34a',
    desc: '8 items · ₹650 · 18 minutes',
    params: { number_of_items: 8, total_amount: 650, time_spent: 18 }
  },
  {
    id: 'tampering', label: '💰 Price Tampering', color: '#dc2626',
    desc: '2 items · ₹4,500 · 2 minutes',
    params: { number_of_items: 2, total_amount: 4500, time_spent: 2 }
  },
  {
    id: 'missed', label: '📦 Missed Scans', color: '#dc2626',
    desc: '28 items · ₹120 · 4 minutes',
    params: { number_of_items: 28, total_amount: 120, time_spent: 4 }
  },
  {
    id: 'speedrun', label: '⚡ Speed Run', color: '#f59e0b',
    desc: '20 items · ₹3,000 · 1 minute',
    params: { number_of_items: 20, total_amount: 3000, time_spent: 1 }
  },
]

function FraudSimulator() {
  const [result, setResult] = useState(null)
  const [active, setActive] = useState(null)
  const [loading, setLoading] = useState(false)

  const runScenario = async (scenario) => {
    setActive(scenario.id)
    setLoading(true)
    setResult(null)
    try {
      const res = await fetch(`${API}/fraud_check`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(scenario.params)
      })
      const data = await res.json()
      setResult({ scenario, data })
    } catch { setResult(null) }
    setLoading(false)
  }

  return (
    <div className="simulator-page">
      <div style={{ marginBottom: 20 }}>
        <h2 style={{ fontFamily: 'var(--font-main)', fontWeight: 700, fontSize: '1.3rem' }}>
          🎯 Fraud Simulator
        </h2>
        <p style={{ color: '#6b7280', fontSize: '0.85rem', marginTop: 4 }}>
          Live AI fraud detection demo — click a scenario to see the model in action
        </p>
      </div>

      <div className="simulator-scenarios">
        {FRAUD_SCENARIOS.map(s => (
          <button
            key={s.id}
            className={`simulator-btn ${active === s.id ? 'active' : ''}`}
            style={{ '--scenario-color': s.color }}
            onClick={() => runScenario(s)}
            disabled={loading}
          >
            <div className="sim-btn-label">{s.label}</div>
            <div className="sim-btn-desc">{s.desc}</div>
          </button>
        ))}
      </div>

      {loading && (
        <div className="simulator-loading">
          <div className="processing-spinner" />
          <span>Running AI fraud detection...</span>
        </div>
      )}

      {result && !loading && (() => {
        const { scenario, data } = result
        const exp = data.explanation
        const score = data.fraud_score
        const fraudLvl = score < 0.3 ? 'low' : score < 0.6 ? 'med' : 'high'
        const isHigh = data.is_suspicious
        return (
          <div className="simulator-result">
            <div className="sim-result-header">
              <span style={{ fontSize: '1.8rem' }}>{isHigh ? '🚨' : '✅'}</span>
              <div>
                <div className="sim-result-title" style={{ color: isHigh ? '#dc2626' : '#16a34a' }}>
                  {isHigh ? 'Fraud Detected!' : 'Transaction Clear'}
                </div>
                <div className="sim-result-sub">Scenario: {scenario.label}</div>
              </div>
            </div>

            <div className="sim-result-score">
              <div className="sim-score-bar-wrap">
                <div className="sim-score-bar-track">
                  <div
                    className={`sim-score-bar-fill ${fraudLvl}`}
                    style={{ width: `${(score * 100).toFixed(0)}%` }}
                  />
                </div>
                <div className="sim-score-label">
                  Fraud Score: <strong>{(score * 100).toFixed(1)}%</strong>
                  {' '}({exp?.severity_label || ''})
                </div>
              </div>
            </div>

            <FraudExplanationPanel explanation={exp} />

            <div className="sim-params">
              <div className="sim-param-title">Input Parameters</div>
              <div className="sim-param-grid">
                {Object.entries(result.scenario.params).map(([k, v]) => (
                  <div key={k} className="sim-param-item">
                    <span>{k.replace(/_/g, ' ')}</span>
                    <strong>{k === 'total_amount' ? `₹${v}` : k === 'time_spent' ? `${v} min` : v}</strong>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )
      })()}
    </div>
  )
}

// ============================================================
// ORDERS / ANALYTICS
// ============================================================
function AnalyticsPage() {
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    apiCall('/analytics')
      .then(r => r.json())
      .then(d => { setData(d); setLoading(false) })
      .catch(() => setLoading(false))
  }, [])

  if (loading) return <div className="empty-state"><div className="processing-spinner" /><div className="empty-state-title">Loading...</div></div>

  if (!data || data.total_transactions === 0) {
    return (
      <div className="empty-state">
        <div className="empty-state-icon">📊</div>
        <div className="empty-state-title">No orders yet</div>
        <div className="empty-state-text">Place your first order to see analytics</div>
      </div>
    )
  }

  return (
    <div>
      <div style={{ marginBottom: 20 }}>
        <h2 style={{ fontFamily: 'var(--font-main)', fontWeight: 700, fontSize: '1.3rem' }}>My Analytics</h2>
        <p style={{ color: '#6b7280', fontSize: '0.85rem' }}>Your shopping insights powered by AI</p>
      </div>

      <div className="stats-grid">
        {[
          ['🧾', data.total_transactions, 'Orders'],
          ['💰', `₹${data.total_revenue.toLocaleString()}`, 'Total Spent'],
          ['🛒', `₹${data.avg_cart_value}`, 'Avg Order'],
          ['🚨', `${data.flagged_percentage}%`, 'Flagged'],
        ].map(([icon, val, label], i) => (
          <div className="stat-card" key={i}>
            <div className="stat-card-icon">{icon}</div>
            <div className="stat-card-value">{val}</div>
            <div className="stat-card-label">{label}</div>
          </div>
        ))}
      </div>

      <div className="section-card">
        <div className="section-title">Recent Orders</div>
        <div style={{ overflowX: 'auto' }}>
          <table className="data-table">
            <thead>
              <tr>
                <th>Order ID</th>
                <th>Total</th>
                <th>Fraud Score</th>
                <th>Status</th>
                <th>Trust</th>
              </tr>
            </thead>
            <tbody>
              {data.recent_transactions.map((tx, i) => (
                <tr key={i}>
                  <td style={{ fontFamily: "'Inter', monospace", fontSize: '0.8rem' }}>{tx.transaction_id}</td>
                  <td style={{ fontWeight: 600 }}>₹{tx.total}</td>
                  <td>
                    <span style={{ color: tx.fraud_score < 0.3 ? '#16a34a' : tx.fraud_score < 0.6 ? '#f59e0b' : '#dc2626', fontWeight: 600 }}>
                      {(tx.fraud_score * 100).toFixed(1)}%
                    </span>
                  </td>
                  <td>
                    <span className={`badge ${tx.rl_decision === 'allow_exit' ? 'badge-green' : 'badge-red'}`}>
                      {tx.rl_decision === 'allow_exit' ? '✓ Allowed' : '⚠ Flagged'}
                    </span>
                  </td>
                  <td style={{ fontWeight: 600 }}>{tx.trust_score}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

// ============================================================
// MAIN APP
// ============================================================
function App() {
  const [user, setUser] = useState(null)
  const [page, setPage] = useState('products')
  const [products, setProducts] = useState([])
  const [cart, setCart] = useState([])
  const [cartCount, setCartCount] = useState(0)
  const [receipt, setReceipt] = useState(null)
  const [processing, setProcessing] = useState(false)
  const [procSteps, setProcSteps] = useState([])
  const [toast, setToast] = useState('')
  const [toastVis, setToastVis] = useState(false)
  const [search, setSearch] = useState('')
  const [lastTxId, setLastTxId] = useState('')
  const [showDropdown, setShowDropdown] = useState(false)
  const { getElapsed, reset: resetTimer } = useSessionTimer()

  // Check stored auth on load
  useEffect(() => {
    const stored = localStorage.getItem('smartcart_user')
    if (stored) {
      try { setUser(JSON.parse(stored)) } catch { localStorage.clear() }
    }
  }, [])

  // Load products
  useEffect(() => {
    fetch(`${API}/products`)
      .then(r => r.json())
      .then(d => setProducts(d.products))
      .catch(() => { })
  }, [])

  const showToast = (m) => {
    setToast(m); setToastVis(true)
    setTimeout(() => setToastVis(false), 2000)
  }

  const handleLogin = (u) => { setUser(u); showToast(`Welcome, ${u.name}!`) }

  const handleLogout = () => {
    localStorage.removeItem('smartcart_token')
    localStorage.removeItem('smartcart_user')
    setUser(null); setCart([]); setCartCount(0); setPage('products')
    setShowDropdown(false)
  }

  const refreshCart = useCallback(async () => {
    try {
      const r = await apiCall('/cart')
      const d = await r.json()
      setCart(d.items); setCartCount(d.count)
    } catch { }
  }, [])

  const addToCart = async (id) => {
    const r = await apiCall('/add_to_cart', {
      method: 'POST',
      body: JSON.stringify({ product_id: id })
    })
    const d = await r.json()
    setCartCount(d.cart_count)
    showToast(d.message)
    refreshCart()
  }

  const updateQty = async (id, qty) => {
    await apiCall('/update_cart', {
      method: 'POST',
      body: JSON.stringify({ product_id: id, quantity: qty })
    })
    refreshCart()
  }

  const removeItem = async (id) => {
    await apiCall('/update_cart', {
      method: 'POST',
      body: JSON.stringify({ product_id: id, quantity: 0 })
    })
    refreshCart()
  }

  const clearCart = async () => {
    await apiCall('/clear_cart', { method: 'POST' })
    setCart([]); setCartCount(0); showToast('Cart cleared')
  }

  const checkout = async () => {
    const elapsedSeconds = getElapsed()  // real session time in seconds
    setProcessing(true)
    const steps = [
      { label: 'Validating payment...', status: 'active' },
      { label: 'Running ML fraud detection...', status: '' },
      { label: 'RL agent analyzing behavior...', status: '' },
      { label: 'Generating QR receipt...', status: '' },
    ]
    setProcSteps([...steps])

    for (let i = 0; i < steps.length; i++) {
      await new Promise(r => setTimeout(r, 550))
      steps[i].status = 'done'
      if (i + 1 < steps.length) steps[i + 1].status = 'active'
      setProcSteps([...steps])
    }

    try {
      // Send real time_spent_seconds to backend
      const r = await apiCall('/checkout', {
        method: 'POST',
        body: JSON.stringify({ time_spent_seconds: elapsedSeconds })
      })
      const d = await r.json()
      await new Promise(r => setTimeout(r, 300))
      setReceipt(d); setLastTxId(d.transaction_id)
      setCartCount(0); setCart([]); setPage('receipt')
      resetTimer()  // reset timer for next session
    } catch {
      alert('Checkout failed. Is the backend running?')
    }
    setProcessing(false)
  }

  // If not logged in, show auth page
  if (!user) {
    return (
      <>
        <Toast msg={toast} visible={toastVis} />
        <AuthPage onLogin={handleLogin} />
      </>
    )
  }

  return (
    <div style={{ minHeight: '100vh', display: 'flex', flexDirection: 'column' }}>
      <Toast msg={toast} visible={toastVis} />
      {processing && <ProcessingOverlay steps={procSteps} />}

      {/* NAVBAR */}
      <nav className="navbar">
        <div className="navbar-inner">
          <div className="navbar-brand" onClick={() => setPage('products')}>
            <div className="brand-icon">🛒</div>
            <h1>SmartCart</h1>
          </div>

          <div className="navbar-search">
            <span className="search-icon">🔍</span>
            <input placeholder="Search for products..." value={search}
              onChange={e => { setSearch(e.target.value); setPage('products') }} />
          </div>

          <div className="navbar-actions">
            <button className={`nav-btn ${page === 'products' ? 'active' : ''}`}
              onClick={() => setPage('products')}>
              <span className="nav-icon">🏪</span>
              <span className="nav-text">Store</span>
            </button>

            <button className={`nav-btn ${page === 'cart' ? 'active' : ''}`}
              onClick={() => { setPage('cart'); refreshCart() }}
              style={{ position: 'relative' }}>
              <span className="nav-icon">🛒</span>
              <span className="nav-text">Cart</span>
              {cartCount > 0 && <span className="cart-badge-nav">{cartCount}</span>}
            </button>

            <button className={`nav-btn ${page === 'verify' ? 'active' : ''}`}
              onClick={() => setPage('verify')}>
              <span className="nav-icon">🚪</span>
              <span className="nav-text">Verify</span>
            </button>

            <button className={`nav-btn ${page === 'simulator' ? 'active' : ''}`}
              onClick={() => setPage('simulator')}>
              <span className="nav-icon">🎯</span>
              <span className="nav-text">Simulator</span>
            </button>

            <button className={`nav-btn ${page === 'analytics' ? 'active' : ''}`}
              onClick={() => setPage('analytics')}>
              <span className="nav-icon">📊</span>
              <span className="nav-text">Orders</span>
            </button>

            {/* User Menu */}
            <div className="user-menu">
              <img className="user-avatar" src={user.avatar} alt={user.name}
                onClick={() => setShowDropdown(!showDropdown)} />
              {showDropdown && (
                <>
                  <div style={{ position: 'fixed', inset: 0, zIndex: 150 }}
                    onClick={() => setShowDropdown(false)} />
                  <div className="user-dropdown">
                    <div className="dropdown-header">
                      <div className="name">{user.name}</div>
                      <div className="email">{user.email}</div>
                    </div>
                    <button className="dropdown-item" onClick={() => { setPage('analytics'); setShowDropdown(false) }}>
                      📦 My Orders
                    </button>
                    <button className="dropdown-item danger" onClick={handleLogout}>
                      🚪 Logout
                    </button>
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      </nav>

      {/* CONTENT */}
      <div className="main-content">
        {page === 'products' && <ProductList products={products} onAdd={addToCart} searchQuery={search} setSearchQuery={setSearch} />}
        {page === 'cart' && <CartPage cart={cart} onUpdateQty={updateQty} onRemove={removeItem} onClear={clearCart} onCheckout={checkout} isProcessing={processing} goShop={() => setPage('products')} />}
        {page === 'receipt' && <ReceiptPage receipt={receipt} onVerify={id => { setLastTxId(id); setPage('verify') }} onNewOrder={() => { setReceipt(null); setPage('products') }} />}
        {page === 'verify' && <VerifyPage prefillId={lastTxId} />}
        {page === 'simulator' && <FraudSimulator />}
        {page === 'analytics' && <AnalyticsPage />}
      </div>

      {/* FOOTER */}
      <footer className="app-footer">
        <div className="footer-links">
          <a href="#">About</a>
          <a href="#">Help</a>
          <a href="#">Privacy</a>
          <a href="#">Terms</a>
        </div>
        <p>© 2026 SmartCart AI — Intelligent Queue-less Checkout</p>
      </footer>
    </div>
  )
}

export default App
