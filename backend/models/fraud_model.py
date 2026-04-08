"""
SmartCart AI — Fraud Detection Model (v2)
Uses Logistic Regression trained on synthetic retail transaction data.
Features: number_of_items, total_amount, time_spent (minutes)
Output: fraud probability (0–1) + human-readable explanation (XAI)
"""

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
import os

class FraudDetector:
    def __init__(self):
        self.model = LogisticRegression(max_iter=1000, random_state=42)
        self.scaler = StandardScaler()
        self.is_trained = False
        self._generate_and_train()

    # ------------------------------------------------------------------ #
    #  Synthetic data generation
    # ------------------------------------------------------------------ #
    def _generate_and_train(self):
        np.random.seed(42)
        n_samples = 2000  # more data = better model

        # ------------------------------------------------------------ #
        # NORMAL transactions (label 0)
        # Key insight: normal shopping can be fast OR slow.
        # The fraud signals are item/amount MISMATCHES, not time alone.
        # ------------------------------------------------------------ #
        n_normal = int(n_samples * 0.80)

        # Normal group A: typical grocery run (few-moderate items)
        n_a = n_normal // 2
        items_a   = np.random.randint(1, 15, n_a)
        amount_a  = items_a * np.random.uniform(30, 180, n_a)   # ₹30–180/item
        time_a    = np.random.uniform(2, 40, n_a)               # 2–40 min

        # Normal group B: bigger basket (more items, still legit prices)
        n_b = n_normal - n_a
        items_b   = np.random.randint(10, 35, n_b)
        amount_b  = items_b * np.random.uniform(25, 150, n_b)   # ₹25–150/item
        time_b    = np.random.uniform(5, 60, n_b)               # 5–60 min

        normal_items  = np.concatenate([items_a, items_b])
        normal_amount = np.concatenate([amount_a, amount_b])
        normal_time   = np.concatenate([time_a, time_b])

        # ------------------------------------------------------------ #
        # FRAUDULENT transactions (label 1)
        # Three distinct patterns — each must be clearly separated
        # from normal in feature space.
        # ------------------------------------------------------------ #
        n_fraud = n_samples - n_normal

        # Pattern A: Price tampering — 1-3 items, but EXTREMELY high total
        # (e.g. barcode swapped for cheaper product)
        n_fa = n_fraud // 3
        fraud_items_a  = np.random.randint(1, 4, n_fa)
        fraud_amount_a = fraud_items_a * np.random.uniform(400, 1200, n_fa)  # ₹400-1200/item
        fraud_time_a   = np.random.uniform(1, 10, n_fa)

        # Pattern B: Missed scans — many items, suspiciously low total
        # (e.g. scanning 1 of every 5 items)
        n_fb = n_fraud // 3
        fraud_items_b  = np.random.randint(18, 55, n_fb)
        fraud_amount_b = fraud_items_b * np.random.uniform(1, 10, n_fb)     # ₹1-10/item (too cheap)
        fraud_time_b   = np.random.uniform(2, 12, n_fb)

        # Pattern C: Speed run — very many items scanned impossibly fast
        n_fc = n_fraud - n_fa - n_fb
        fraud_items_c  = np.random.randint(20, 50, n_fc)
        fraud_amount_c = fraud_items_c * np.random.uniform(30, 150, n_fc)   # legit prices but too fast
        fraud_time_c   = np.random.uniform(0.3, 1.5, n_fc)                 # < 90 seconds for 20+ items

        fraud_items  = np.concatenate([fraud_items_a, fraud_items_b, fraud_items_c])
        fraud_amount = np.concatenate([fraud_amount_a, fraud_amount_b, fraud_amount_c])
        fraud_time   = np.concatenate([fraud_time_a,  fraud_time_b,  fraud_time_c])

        items  = np.concatenate([normal_items, fraud_items])
        amount = np.concatenate([normal_amount, fraud_amount])
        time_s = np.concatenate([normal_time, fraud_time])
        labels = np.array([0]*n_normal + [1]*n_fraud)

        X = np.column_stack([items, amount, time_s])
        self.scaler.fit(X)
        X_scaled = self.scaler.transform(X)
        self.model.fit(X_scaled, labels)
        self.is_trained = True

        # Save dataset for inspection
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
        os.makedirs(data_dir, exist_ok=True)
        df = pd.DataFrame({
            'number_of_items': items,
            'total_amount': np.round(amount, 2),
            'time_spent': np.round(time_s, 2),
            'is_fraud': labels
        })
        df.to_csv(os.path.join(data_dir, 'dataset.csv'), index=False)

        n_fraud_actual = int(np.sum(labels))
        acc = self.model.score(X_scaled, labels)
        print(f"[FraudDetector] Trained on {n_samples} samples ({n_fraud_actual} fraud)")
        print(f"[FraudDetector] Training accuracy: {acc:.1%}")


    # ------------------------------------------------------------------ #
    #  Prediction
    # ------------------------------------------------------------------ #
    def predict(self, number_of_items: int, total_amount: float, time_spent: float) -> float:
        """Return fraud probability between 0 and 1."""
        X = np.array([[number_of_items, total_amount, time_spent]])
        X_scaled = self.scaler.transform(X)
        prob = self.model.predict_proba(X_scaled)[0][1]  # P(fraud)
        return float(round(prob, 4))

    # ------------------------------------------------------------------ #
    #  XAI: Human-readable explanation
    # ------------------------------------------------------------------ #
    def explain(self, number_of_items: int, total_amount: float, time_spent: float) -> dict:
        """
        Returns a human-readable explanation of the fraud decision.
        Uses rule-based thresholds aligned with training data patterns.
        """
        fraud_score = self.predict(number_of_items, total_amount, time_spent)
        reasons = []
        flags = []

        # --- Pattern A: Price tampering —  few items + high total ---
        avg_price_per_item = total_amount / max(number_of_items, 1)
        if number_of_items <= 4 and avg_price_per_item > 300:
            reasons.append("🔴 High amount detected for very few items — possible price tampering")
            flags.append("price_tampering")
        elif number_of_items <= 6 and avg_price_per_item > 200:
            reasons.append("🟡 Unusually high average item value")
            flags.append("high_avg_price")

        # --- Pattern B: Missed scans — many items + very low total ---
        if number_of_items >= 15 and avg_price_per_item < 20:
            reasons.append("🔴 Too many items for the amount paid — possible missed scans")
            flags.append("missed_scans")
        elif number_of_items >= 10 and avg_price_per_item < 30:
            reasons.append("🟡 Lower than expected amount for the cart size")
            flags.append("low_amount_for_items")

        # --- Pattern C: Speed run — very fast shopping ---
        if time_spent < 1.5 and number_of_items >= 5:
            reasons.append("🔴 Cart completed suspiciously fast — possible automated/fraudulent scan")
            flags.append("speed_run")
        elif time_spent < 3.0 and number_of_items >= 8:
            reasons.append("🟡 Shopping completed unusually quickly for cart size")
            flags.append("fast_checkout")

        # --- All clear ---
        if not reasons:
            if fraud_score < 0.15:
                reasons.append("✅ Normal shopping pattern — transaction looks legitimate")
            elif fraud_score < 0.3:
                reasons.append("✅ Shopping pattern within acceptable range")
            else:
                reasons.append("🟡 Slightly unusual pattern — monitoring recommended")

        # Severity level
        if fraud_score >= 0.6:
            severity = "high"
            severity_label = "High Risk"
        elif fraud_score >= 0.3:
            severity = "medium"
            severity_label = "Medium Risk"
        else:
            severity = "low"
            severity_label = "Low Risk"

        return {
            "fraud_score": fraud_score,
            "severity": severity,
            "severity_label": severity_label,
            "reasons": reasons,
            "flags": flags,
            "summary": reasons[0] if reasons else "Transaction analyzed",
            "stats": {
                "avg_price_per_item": round(avg_price_per_item, 2),
                "items": number_of_items,
                "total": total_amount,
                "time_minutes": round(time_spent, 2)
            }
        }
