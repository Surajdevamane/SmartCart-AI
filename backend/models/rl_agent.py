"""
SmartCart AI — Reinforcement Learning Agent (Q-Learning)
Decides whether to allow exit or flag for verification based on
transaction state (number_of_items, time_spent, fraud_score).
"""

import numpy as np
import os, json, pickle

class RLAgent:
    """
    Q-Learning agent for exit verification decisions.

    State space (discretized):
        - number_of_items:  0 = low (1-5), 1 = medium (6-15), 2 = high (16+)
        - time_spent:       0 = fast (<5m), 1 = normal (5-30m), 2 = slow (>30m)
        - fraud_score:      0 = low (<0.3), 1 = medium (0.3-0.6), 2 = high (>0.6)

    Action space:
        0 = allow_exit
        1 = flag_for_check
    """

    ACTIONS = ['allow_exit', 'flag_for_check']

    def __init__(self, alpha=0.1, gamma=0.95, epsilon=0.1):
        self.alpha = alpha        # learning rate
        self.gamma = gamma        # discount factor
        self.epsilon = epsilon    # exploration rate
        # Q-table: 3 x 3 x 3 states, 2 actions
        self.q_table = np.zeros((3, 3, 3, 2))
        self.q_file = os.path.join(os.path.dirname(__file__), 'q_table.pkl')
        self._load_or_train()

    # ------------------------------------------------------------------ #
    #  Discretize continuous features into state indices
    # ------------------------------------------------------------------ #
    @staticmethod
    def _discretize(number_of_items: int, time_spent: float, fraud_score: float):
        # items
        if number_of_items <= 5:
            s_items = 0
        elif number_of_items <= 15:
            s_items = 1
        else:
            s_items = 2

        # time
        if time_spent < 5:
            s_time = 0
        elif time_spent <= 30:
            s_time = 1
        else:
            s_time = 2

        # fraud score
        if fraud_score < 0.3:
            s_fraud = 0
        elif fraud_score <= 0.6:
            s_fraud = 1
        else:
            s_fraud = 2

        return (s_items, s_time, s_fraud)

    # ------------------------------------------------------------------ #
    #  Training on simulated episodes
    # ------------------------------------------------------------------ #
    def _simulate_reward(self, state, action, true_fraud):
        """
        Reward function:
          +10  correct allow   (not fraud & allow)
          -20  missed fraud    (fraud & allow)
          -5   unnecessary flag (not fraud & flag)
          +5   caught fraud    (fraud & flag)
        """
        if true_fraud:
            return -20 if action == 0 else 5
        else:
            return 10 if action == 0 else -5

    def _train(self, episodes=10000):
        np.random.seed(42)
        for _ in range(episodes):
            # random state
            n_items = np.random.randint(1, 40)
            time_s  = np.random.uniform(1, 60)
            # correlate fraud score with suspicious patterns
            base_fraud = np.random.random()
            if n_items > 20 and time_s < 5:
                base_fraud = min(1.0, base_fraud + 0.4)
            if n_items <= 3 and time_s < 3:
                base_fraud = min(1.0, base_fraud + 0.3)

            true_fraud = base_fraud > 0.5

            state = self._discretize(n_items, time_s, base_fraud)

            # epsilon-greedy
            if np.random.random() < self.epsilon:
                action = np.random.randint(2)
            else:
                action = int(np.argmax(self.q_table[state]))

            reward = self._simulate_reward(state, action, true_fraud)

            # Q-update (no next state — single step episode)
            old_q = self.q_table[state][action]
            self.q_table[state][action] = old_q + self.alpha * (reward - old_q)

        print(f"[RLAgent] Trained over {episodes} episodes")

    def _load_or_train(self):
        if os.path.exists(self.q_file):
            with open(self.q_file, 'rb') as f:
                self.q_table = pickle.load(f)
            print("[RLAgent] Loaded pre-trained Q-table")
        else:
            self._train()
            self._save()

    def _save(self):
        with open(self.q_file, 'wb') as f:
            pickle.dump(self.q_table, f)
        print("[RLAgent] Q-table saved")

    # ------------------------------------------------------------------ #
    #  Decision
    # ------------------------------------------------------------------ #
    def decide(self, number_of_items: int, time_spent: float, fraud_score: float):
        state = self._discretize(number_of_items, time_spent, fraud_score)
        q_values = self.q_table[state]
        action = int(np.argmax(q_values))
        confidence = float(np.max(q_values) - np.min(q_values))
        trust_score = max(0, min(100, int(50 + (q_values[0] - q_values[1]) * 3)))

        return {
            'action': self.ACTIONS[action],
            'action_label': 'Allow Exit' if action == 0 else 'Flag for Verification',
            'q_values': {'allow_exit': round(float(q_values[0]), 2),
                         'flag_for_check': round(float(q_values[1]), 2)},
            'trust_score': trust_score,
            'confidence': round(confidence, 2)
        }
