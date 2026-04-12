"""
SmartCart AI — Flask Backend (v3)
No-auth, no-MongoDB version. Everything runs in-memory.
Deployed on Hugging Face Spaces — serves built React frontend + REST API.
"""

import os, sys

# ── Allow `from models.xxx` and `from utils.xxx` to work when executed as
#    `backend.app` via gunicorn (sys.path needs the backend dir on it).
BACKEND_DIR = os.path.dirname(os.path.abspath(__file__))
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

from flask import Flask, request, jsonify, send_from_directory, send_file
from flask_cors import CORS
import uuid, json, random, time, threading
from datetime import datetime

from models.fraud_model import FraudDetector
from models.rl_agent import RLAgent
from utils.qr_generator import generate_qr

# ------------------------------------------------------------------ #
#  App Setup
# ------------------------------------------------------------------ #
STATIC_DIR = os.path.join(BACKEND_DIR, 'static')
app = Flask(__name__, static_folder=STATIC_DIR, static_url_path='')
CORS(app)

# ------------------------------------------------------------------ #
#  In-Memory Store (replaces MongoDB entirely)
# ------------------------------------------------------------------ #
_lock = threading.Lock()
_carts: dict = {}          # session_id -> {product_id_str: qty}
_transactions: list = []   # all transactions (newest first)

# ------------------------------------------------------------------ #
#  Initialize AI models
# ------------------------------------------------------------------ #
print("=" * 50)
print("  SmartCart AI v3 — Initializing (No-Auth Mode)...")
print("=" * 50)
fraud_detector = FraudDetector()
rl_agent = RLAgent()
print("=" * 50)
print("  All systems ready!")
print("=" * 50)

# ------------------------------------------------------------------ #
#  Product Catalog with Real Images
# ------------------------------------------------------------------ #
PRODUCTS = [
    # ===================== FRUITS (10) =====================
    {"id": 1,  "name": "Organic Bananas",       "price": 35,   "category": "Fruits",        "image": "https://images.unsplash.com/photo-1571771894821-ce9b6c11b08e?w=400&h=400&fit=crop", "weight": "1 dozen",  "rating": 4.5},
    {"id": 2,  "name": "Fresh Strawberries",     "price": 120,  "category": "Fruits",        "image": "https://images.unsplash.com/photo-1464965911861-746a04b4bca6?w=400&h=400&fit=crop", "weight": "250g",     "rating": 4.7},
    {"id": 3,  "name": "Avocado",                "price": 90,   "category": "Fruits",        "image": "https://images.unsplash.com/photo-1523049673857-eb18f1d7b578?w=400&h=400&fit=crop", "weight": "2 pcs",    "rating": 4.3},
    {"id": 4,  "name": "Red Apples",             "price": 180,  "category": "Fruits",        "image": "https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400&h=400&fit=crop", "weight": "1 kg",     "rating": 4.6},
    {"id": 5,  "name": "Seedless Grapes",        "price": 95,   "category": "Fruits",        "image": "https://images.unsplash.com/photo-1537640538966-79f369143f8f?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.4},
    {"id": 6,  "name": "Fresh Mangoes",          "price": 150,  "category": "Fruits",        "image": "https://images.unsplash.com/photo-1553279768-865429fa0078?w=400&h=400&fit=crop", "weight": "1 kg",     "rating": 4.8},
    {"id": 7,  "name": "Watermelon",             "price": 45,   "category": "Fruits",        "image": "https://images.unsplash.com/photo-1587049352846-4a222e784d38?w=400&h=400&fit=crop", "weight": "1 pc",     "rating": 4.2},
    {"id": 8,  "name": "Kiwi Fruit",             "price": 110,  "category": "Fruits",        "image": "https://images.unsplash.com/photo-1618897996318-5a901fa6ca71?w=400&h=400&fit=crop", "weight": "4 pcs",    "rating": 4.3},
    {"id": 9,  "name": "Oranges",                "price": 80,   "category": "Fruits",        "image": "https://images.unsplash.com/photo-1547514701-42782101795e?w=400&h=400&fit=crop", "weight": "1 kg",     "rating": 4.5},
    {"id": 10, "name": "Pomegranate",            "price": 65,   "category": "Fruits",        "image": "https://images.unsplash.com/photo-1615485290382-441e4d049cb5?w=400&h=400&fit=crop", "weight": "2 pcs",    "rating": 4.4},

    # ===================== VEGETABLES (10) =====================
    {"id": 11, "name": "Baby Spinach",           "price": 45,   "category": "Vegetables",    "image": "https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=400&h=400&fit=crop", "weight": "200g",     "rating": 4.2},
    {"id": 12, "name": "Cherry Tomatoes",        "price": 60,   "category": "Vegetables",    "image": "https://images.unsplash.com/photo-1546470427-0d4db154ceb8?w=400&h=400&fit=crop", "weight": "250g",     "rating": 4.3},
    {"id": 13, "name": "Broccoli",               "price": 70,   "category": "Vegetables",    "image": "https://images.unsplash.com/photo-1459411552884-841db9b3cc2a?w=400&h=400&fit=crop", "weight": "350g",     "rating": 4.0},
    {"id": 14, "name": "Bell Peppers Mix",       "price": 85,   "category": "Vegetables",    "image": "https://images.unsplash.com/photo-1563565375-f3fdfdbefa83?w=400&h=400&fit=crop", "weight": "3 pcs",    "rating": 4.1},
    {"id": 15, "name": "Fresh Mushrooms",        "price": 75,   "category": "Vegetables",    "image": "https://images.unsplash.com/photo-1504545102780-26774c1bb073?w=400&h=400&fit=crop", "weight": "200g",     "rating": 4.4},
    {"id": 16, "name": "Carrots",                "price": 30,   "category": "Vegetables",    "image": "https://images.unsplash.com/photo-1598170845058-32b9d6a5da37?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.2},
    {"id": 17, "name": "Potatoes",               "price": 35,   "category": "Vegetables",    "image": "https://images.unsplash.com/photo-1518977676601-b53f82efa40a?w=400&h=400&fit=crop", "weight": "1 kg",     "rating": 4.3},
    {"id": 18, "name": "Onions",                 "price": 25,   "category": "Vegetables",    "image": "https://images.unsplash.com/photo-1618512496248-a07fe83aa8cb?w=400&h=400&fit=crop", "weight": "1 kg",     "rating": 4.1},
    {"id": 19, "name": "Cucumber",               "price": 20,   "category": "Vegetables",    "image": "https://images.unsplash.com/photo-1449300079323-02e209d9d3a6?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.0},
    {"id": 20, "name": "Sweet Corn",             "price": 55,   "category": "Vegetables",    "image": "https://images.unsplash.com/photo-1551754655-cd27e38d2076?w=400&h=400&fit=crop", "weight": "2 pcs",    "rating": 4.2},

    # ===================== DAIRY & EGGS (8) =====================
    {"id": 21, "name": "Full Cream Milk",        "price": 65,   "category": "Dairy & Eggs",  "image": "https://images.unsplash.com/photo-1563636619-e9143da7973b?w=400&h=400&fit=crop", "weight": "1 L",      "rating": 4.5},
    {"id": 22, "name": "Greek Yogurt",           "price": 85,   "category": "Dairy & Eggs",  "image": "https://images.unsplash.com/photo-1488477181946-6428a0291777?w=400&h=400&fit=crop", "weight": "400g",     "rating": 4.6},
    {"id": 23, "name": "Farm Fresh Eggs",        "price": 110,  "category": "Dairy & Eggs",  "image": "https://images.unsplash.com/photo-1582722872445-44dc5f7e3c8f?w=400&h=400&fit=crop", "weight": "12 pcs",   "rating": 4.7},
    {"id": 24, "name": "Cheddar Cheese",         "price": 195,  "category": "Dairy & Eggs",  "image": "https://images.unsplash.com/photo-1486297678162-eb2a19b0a32d?w=400&h=400&fit=crop", "weight": "200g",     "rating": 4.4},
    {"id": 25, "name": "Amul Butter",            "price": 55,   "category": "Dairy & Eggs",  "image": "https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d?w=400&h=400&fit=crop", "weight": "100g",     "rating": 4.5},
    {"id": 26, "name": "Paneer (Cottage Cheese)","price": 90,   "category": "Dairy & Eggs",  "image": "https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400&h=400&fit=crop", "weight": "200g",     "rating": 4.5},
    {"id": 27, "name": "Mozzarella Cheese",      "price": 160,  "category": "Dairy & Eggs",  "image": "https://images.unsplash.com/photo-1634487359989-3e90c9432133?w=400&h=400&fit=crop", "weight": "200g",     "rating": 4.3},
    {"id": 28, "name": "Cream",                  "price": 45,   "category": "Dairy & Eggs",  "image": "https://images.unsplash.com/photo-1559598467-f8b76c8155d0?w=400&h=400&fit=crop", "weight": "200ml",    "rating": 4.2},

    # ===================== BAKERY (7) =====================
    {"id": 29, "name": "Sourdough Bread",        "price": 75,   "category": "Bakery",        "image": "https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400&h=400&fit=crop", "weight": "400g",     "rating": 4.6},
    {"id": 30, "name": "Fresh Croissants",       "price": 120,  "category": "Bakery",        "image": "https://images.unsplash.com/photo-1555507036-ab1f4038024a?w=400&h=400&fit=crop", "weight": "4 pcs",    "rating": 4.8},
    {"id": 31, "name": "Blueberry Muffins",      "price": 140,  "category": "Bakery",        "image": "https://images.unsplash.com/photo-1607958996333-41aef7caefaa?w=400&h=400&fit=crop", "weight": "4 pcs",    "rating": 4.5},
    {"id": 32, "name": "Garlic Bread",           "price": 65,   "category": "Bakery",        "image": "https://www.ambitiouskitchen.com/wp-content/uploads/2023/02/Garlic-Bread-4.jpg", "weight": "1 pc",     "rating": 4.3},
    {"id": 33, "name": "Chocolate Cake",         "price": 350,  "category": "Bakery",        "image": "https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.9},
    {"id": 34, "name": "White Bread",            "price": 40,   "category": "Bakery",        "image": "https://images.unsplash.com/photo-1598373182133-52452f7691ef?w=400&h=400&fit=crop", "weight": "400g",     "rating": 4.2},
    {"id": 35, "name": "Donuts Assorted",        "price": 180,  "category": "Bakery",        "image": "https://images.unsplash.com/photo-1551024601-bec78aea704b?w=400&h=400&fit=crop", "weight": "6 pcs",    "rating": 4.7},

    # ===================== MEAT & SEAFOOD (6) =====================
    {"id": 36, "name": "Chicken Breast",         "price": 220,  "category": "Meat & Seafood","image": "https://images.unsplash.com/photo-1604503468506-a8da13d82571?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.4},
    {"id": 37, "name": "Lamb Mince",             "price": 380,  "category": "Meat & Seafood","image": "https://images.unsplash.com/photo-1602470520998-f4a52199a3d6?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.3},
    {"id": 38, "name": "Atlantic Salmon",        "price": 350,  "category": "Meat & Seafood","image": "https://images.unsplash.com/photo-1574781330855-d0db8cc6a79c?w=400&h=400&fit=crop", "weight": "250g",     "rating": 4.7},
    {"id": 39, "name": "Tiger Prawns",           "price": 420,  "category": "Meat & Seafood","image": "https://images.unsplash.com/photo-1565680018093-ebb6b9ab5460?w=400&h=400&fit=crop", "weight": "300g",     "rating": 4.6},
    {"id": 40, "name": "Chicken Wings",          "price": 180,  "category": "Meat & Seafood","image": "https://images.unsplash.com/photo-1527477396000-e27163b481c2?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.5},
    {"id": 41, "name": "Mutton Curry Cut",       "price": 550,  "category": "Meat & Seafood","image": "https://images.unsplash.com/photo-1603048297172-c92544798d5a?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.4},

    # ===================== BEVERAGES (10) =====================
    {"id": 42, "name": "Orange Juice",           "price": 80,   "category": "Beverages",     "image": "https://images.unsplash.com/photo-1621506289937-a8e4df240d0b?w=400&h=400&fit=crop", "weight": "1 L",      "rating": 4.5},
    {"id": 43, "name": "Cold Brew Coffee",       "price": 125,  "category": "Beverages",     "image": "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=400&h=400&fit=crop", "weight": "250ml",    "rating": 4.8},
    {"id": 44, "name": "Green Tea",              "price": 160,  "category": "Beverages",     "image": "https://images.unsplash.com/photo-1556881286-fc6915169721?w=400&h=400&fit=crop", "weight": "25 bags",  "rating": 4.4},
    {"id": 45, "name": "Coconut Water",          "price": 40,   "category": "Beverages",     "image": "https://images.unsplash.com/photo-1525385133512-2f3bdd039054?w=400&h=400&fit=crop", "weight": "330ml",    "rating": 4.3},
    {"id": 46, "name": "Coca Cola",              "price": 40,   "category": "Beverages",     "image": "https://images.unsplash.com/photo-1554866585-cd94860890b7?w=400&h=400&fit=crop", "weight": "750ml",    "rating": 4.2},
    {"id": 47, "name": "Mango Juice",            "price": 55,   "category": "Beverages",     "image": "https://images.unsplash.com/photo-1546173159-315724a31696?w=400&h=400&fit=crop", "weight": "1 L",      "rating": 4.5},
    {"id": 48, "name": "Mineral Water",          "price": 20,   "category": "Beverages",     "image": "https://images.unsplash.com/photo-1548839140-29a749e1cf4d?w=400&h=400&fit=crop", "weight": "1 L",      "rating": 4.0},
    {"id": 49, "name": "Lassi (Sweet)",          "price": 35,   "category": "Beverages",     "image": "https://images.unsplash.com/photo-1626200419199-391ae4be7a41?w=400&h=400&fit=crop", "weight": "250ml",    "rating": 4.6},
    {"id": 50, "name": "Iced Tea Lemon",         "price": 50,   "category": "Beverages",     "image": "https://images.unsplash.com/photo-1556679343-c7306c1976bc?w=400&h=400&fit=crop", "weight": "500ml",    "rating": 4.3},
    {"id": 51, "name": "Almond Milk",            "price": 120,  "category": "Beverages",     "image": "https://images.unsplash.com/photo-1600788907416-456578634209?w=400&h=400&fit=crop", "weight": "1 L",      "rating": 4.4},

    # ===================== SNACKS & MUNCHIES (10) =====================
    {"id": 52, "name": "Dark Chocolate",         "price": 95,   "category": "Snacks",        "image": "https://images.unsplash.com/photo-1481391319762-47dff72954d9?w=400&h=400&fit=crop", "weight": "100g",     "rating": 4.7},
    {"id": 53, "name": "Mixed Nuts",             "price": 320,  "category": "Snacks",        "image": "https://images.unsplash.com/photo-1536591375323-0630f7e97e92?w=400&h=400&fit=crop", "weight": "250g",     "rating": 4.8},
    {"id": 54, "name": "Potato Chips",           "price": 55,   "category": "Snacks",        "image": "https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=400&h=400&fit=crop", "weight": "150g",     "rating": 4.2},
    {"id": 55, "name": "Popcorn",                "price": 40,   "category": "Snacks",        "image": "https://images.unsplash.com/photo-1578849278619-e73505e9610f?w=400&h=400&fit=crop", "weight": "100g",     "rating": 4.1},
    {"id": 56, "name": "Cookies Assorted",       "price": 75,   "category": "Snacks",        "image": "https://images.unsplash.com/photo-1499636136210-6f4ee915583e?w=400&h=400&fit=crop", "weight": "200g",     "rating": 4.5},
    {"id": 57, "name": "Peanut Butter",          "price": 180,  "category": "Snacks",        "image": "https://images.unsplash.com/photo-1612456225541-cc18deb0d7fb?w=400&h=400&fit=crop", "weight": "350g",     "rating": 4.6},
    {"id": 58, "name": "Nachos & Salsa",         "price": 110,  "category": "Snacks",        "image": "https://images.unsplash.com/photo-1513456852971-30c0b8199d4d?w=400&h=400&fit=crop", "weight": "200g",     "rating": 4.4},
    {"id": 59, "name": "Granola Bars",           "price": 160,  "category": "Snacks",        "image": "https://images.unsplash.com/photo-1490567674786-2df2c83e8c70?w=400&h=400&fit=crop", "weight": "6 pcs",    "rating": 4.3},
    {"id": 60, "name": "Roasted Almonds",        "price": 250,  "category": "Snacks",        "image": "https://images.unsplash.com/photo-1508061253366-f7da158b6d46?w=400&h=400&fit=crop", "weight": "200g",     "rating": 4.7},
    {"id": 61, "name": "Trail Mix",              "price": 200,  "category": "Snacks",        "image": "https://images.unsplash.com/photo-1604068549290-dea0e4a305ca?w=400&h=400&fit=crop", "weight": "300g",     "rating": 4.5},

    # ===================== PANTRY STAPLES (10) =====================
    {"id": 62, "name": "Basmati Rice",           "price": 130,  "category": "Pantry",        "image": "https://images.unsplash.com/photo-1586201375761-83865001e31c?w=400&h=400&fit=crop", "weight": "1 kg",     "rating": 4.5},
    {"id": 63, "name": "Extra Virgin Olive Oil", "price": 280,  "category": "Pantry",        "image": "https://images.unsplash.com/photo-1474979266404-7eaacbcd87c5?w=400&h=400&fit=crop", "weight": "500ml",    "rating": 4.6},
    {"id": 64, "name": "Organic Honey",          "price": 210,  "category": "Pantry",        "image": "https://images.unsplash.com/photo-1558642452-9d2a7deb7f62?w=400&h=400&fit=crop", "weight": "350g",     "rating": 4.7},
    {"id": 65, "name": "Penne Pasta",            "price": 85,   "category": "Pantry",        "image": "https://images.unsplash.com/photo-1551462147-ff29053bfc14?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.3},
    {"id": 66, "name": "Tomato Ketchup",         "price": 110,  "category": "Pantry",        "image": "https://images.unsplash.com/photo-1472476443507-c7a5948772fc?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.4},
    {"id": 67, "name": "Soy Sauce",              "price": 65,   "category": "Pantry",        "image": "https://images.unsplash.com/photo-1590301157284-4e08f2af27d3?w=400&h=400&fit=crop", "weight": "200ml",    "rating": 4.2},
    {"id": 68, "name": "Atta (Wheat Flour)",     "price": 55,   "category": "Pantry",        "image": "https://images.unsplash.com/photo-1574323347407-f5e1ad6d020b?w=400&h=400&fit=crop", "weight": "1 kg",     "rating": 4.5},
    {"id": 69, "name": "Sugar",                  "price": 45,   "category": "Pantry",        "image": "https://images.unsplash.com/photo-1581268593809-d73ffc5e70fb?w=400&h=400&fit=crop", "weight": "1 kg",     "rating": 4.1},
    {"id": 70, "name": "Salt",                   "price": 20,   "category": "Pantry",        "image": "https://images.unsplash.com/photo-1518110925495-5fe2fda0442c?w=400&h=400&fit=crop", "weight": "1 kg",     "rating": 4.0},
    {"id": 71, "name": "Cooking Oil",            "price": 150,  "category": "Pantry",        "image": "https://images.unsplash.com/photo-1620706857370-e1b9770e8bb1?w=400&h=400&fit=crop", "weight": "1 L",      "rating": 4.3},

    # ===================== FROZEN FOOD (6) =====================
    {"id": 72, "name": "Frozen Peas",            "price": 65,   "category": "Frozen",        "image": "https://images.unsplash.com/photo-1587735243615-c03f25aaff15?w=400&h=400&fit=crop", "weight": "500g",     "rating": 4.3},
    {"id": 73, "name": "Ice Cream Vanilla",      "price": 180,  "category": "Frozen",        "image": "https://images.unsplash.com/photo-1497034825429-c343d7c6a68f?w=400&h=400&fit=crop", "weight": "500ml",    "rating": 4.8},
    {"id": 74, "name": "Frozen French Fries",    "price": 120,  "category": "Frozen",        "image": "https://images.unsplash.com/photo-1573080496219-bb080dd4f877?w=400&h=400&fit=crop", "weight": "450g",     "rating": 4.4},
    {"id": 75, "name": "Frozen Pizza",           "price": 250,  "category": "Frozen",        "image": "https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=400&h=400&fit=crop", "weight": "1 pc",     "rating": 4.6},
    {"id": 76, "name": "Frozen Chicken Nuggets", "price": 200,  "category": "Frozen",        "image": "https://images.unsplash.com/photo-1562967914-608f82629710?w=400&h=400&fit=crop", "weight": "400g",     "rating": 4.3},
    {"id": 77, "name": "Ice Cream Chocolate",    "price": 220,  "category": "Frozen",        "image": "https://images.unsplash.com/photo-1563805042-7684c019e1cb?w=400&h=400&fit=crop", "weight": "500ml",    "rating": 4.7},

    # ===================== SPICES & MASALA (6) =====================
    {"id": 78, "name": "Turmeric Powder",        "price": 35,   "category": "Spices",        "image": "https://images.unsplash.com/photo-1615485290382-441e4d049cb5?w=400&h=400&fit=crop", "weight": "100g",     "rating": 4.5},
    {"id": 79, "name": "Red Chilli Powder",      "price": 40,   "category": "Spices",        "image": "https://images.unsplash.com/photo-1596040033229-a9821ebd058d?w=400&h=400&fit=crop", "weight": "100g",     "rating": 4.4},
    {"id": 80, "name": "Garam Masala",           "price": 55,   "category": "Spices",        "image": "https://images.unsplash.com/photo-1506368249639-73a05d6f6488?w=400&h=400&fit=crop", "weight": "100g",     "rating": 4.6},
    {"id": 81, "name": "Black Pepper",           "price": 75,   "category": "Spices",        "image": "https://images.unsplash.com/photo-1599909533601-aa25f5679eac?w=400&h=400&fit=crop", "weight": "50g",      "rating": 4.3},
    {"id": 82, "name": "Cinnamon Sticks",        "price": 90,   "category": "Spices",        "image": "https://images.unsplash.com/photo-1587131782738-de30ea91a542?w=400&h=400&fit=crop", "weight": "50g",      "rating": 4.5},
    {"id": 83, "name": "Cumin Seeds",            "price": 45,   "category": "Spices",        "image": "https://images.unsplash.com/photo-1601050690597-df0568f70950?w=400&h=400&fit=crop", "weight": "100g",     "rating": 4.2},

    # ===================== PERSONAL CARE (5) =====================
    {"id": 84, "name": "Hand Wash",              "price": 85,   "category": "Personal Care", "image": "https://images.unsplash.com/photo-1583947215259-38e31be8751f?w=400&h=400&fit=crop", "weight": "250ml",    "rating": 4.3},
    {"id": 85, "name": "Toothpaste",             "price": 95,   "category": "Personal Care", "image": "https://images.unsplash.com/photo-1620916566398-39f1143ab7be?w=400&h=400&fit=crop", "weight": "150g",     "rating": 4.4},
    {"id": 86, "name": "Shampoo",                "price": 180,  "category": "Personal Care", "image": "https://images.unsplash.com/photo-1535585209827-a15fcdbc4c2d?w=400&h=400&fit=crop", "weight": "340ml",    "rating": 4.5},
    {"id": 87, "name": "Face Wash",              "price": 150,  "category": "Personal Care", "image": "https://images.unsplash.com/photo-1556228578-0d85b1a4d571?w=400&h=400&fit=crop", "weight": "100ml",    "rating": 4.4},
    {"id": 88, "name": "Soap Bar",               "price": 35,   "category": "Personal Care", "image": "https://images.unsplash.com/photo-1600857544200-b2f666a9a2ec?w=400&h=400&fit=crop", "weight": "100g",     "rating": 4.2},

    # ===================== HOUSEHOLD (5) =====================
    {"id": 89, "name": "Dish Wash Liquid",       "price": 99,   "category": "Household",     "image": "https://images.unsplash.com/photo-1585421514284-efb74c2b69ba?w=400&h=400&fit=crop", "weight": "500ml",    "rating": 4.3},
    {"id": 90, "name": "Floor Cleaner",          "price": 120,  "category": "Household",     "image": "https://images.unsplash.com/photo-1585421514738-01798e348b17?w=400&h=400&fit=crop", "weight": "1 L",      "rating": 4.2},
    {"id": 91, "name": "Paper Towels",           "price": 65,   "category": "Household",     "image": "https://images.unsplash.com/photo-1504274066651-8d31a536b11a?w=400&h=400&fit=crop", "weight": "2 rolls",  "rating": 4.1},
    {"id": 92, "name": "Trash Bags",             "price": 80,   "category": "Household",     "image": "https://images.unsplash.com/photo-1532996122724-e3c354a0b15b?w=400&h=400&fit=crop", "weight": "30 pcs",   "rating": 4.0},
    {"id": 93, "name": "Aluminium Foil",         "price": 95,   "category": "Household",     "image": "https://images.unsplash.com/photo-1583947215259-38e31be8751f?w=400&h=400&fit=crop", "weight": "9m",       "rating": 4.2},
]

# ------------------------------------------------------------------ #
#  Helper: get session_id from request
# ------------------------------------------------------------------ #
def get_session_id():
    """Read session_id from JSON body or query param."""
    data = request.get_json(silent=True) or {}
    sid = data.get('session_id') or request.args.get('session_id', '')
    return sid.strip()

# ------------------------------------------------------------------ #
#  Product Endpoints
# ------------------------------------------------------------------ #

@app.route('/api/products', methods=['GET'])
def get_products():
    return jsonify({"products": PRODUCTS})


# ------------------------------------------------------------------ #
#  Cart Endpoints (session-based, no auth)
# ------------------------------------------------------------------ #

@app.route('/api/cart', methods=['GET'])
def get_cart():
    session_id = request.args.get('session_id', '').strip()
    if not session_id:
        return jsonify({"items": [], "total": 0, "count": 0})

    with _lock:
        cart_items = _carts.get(session_id, {})

    items = []
    total = 0
    for pid_str, qty in cart_items.items():
        product = next((p for p in PRODUCTS if p['id'] == int(pid_str)), None)
        if product:
            item_total = product['price'] * qty
            total += item_total
            items.append({**product, 'quantity': qty, 'item_total': item_total})

    return jsonify({"items": items, "total": round(total, 2), "count": sum(cart_items.values())})


@app.route('/api/add_to_cart', methods=['POST'])
def add_to_cart():
    data = request.get_json() or {}
    session_id = data.get('session_id', '').strip()
    product_id = str(data.get('product_id'))
    quantity = data.get('quantity', 1)

    if not session_id:
        return jsonify({"error": "session_id required"}), 400

    product = next((p for p in PRODUCTS if p['id'] == int(product_id)), None)
    if not product:
        return jsonify({"error": "Product not found"}), 404

    with _lock:
        cart = _carts.setdefault(session_id, {})
        cart[product_id] = cart.get(product_id, 0) + quantity
        cart_count = sum(cart.values())

    return jsonify({"message": f"Added {product['name']}", "cart_count": cart_count})


@app.route('/api/update_cart', methods=['POST'])
def update_cart():
    data = request.get_json() or {}
    session_id = data.get('session_id', '').strip()
    product_id = str(data.get('product_id'))
    quantity = data.get('quantity', 0)

    if not session_id:
        return jsonify({"message": "Cart updated", "cart_count": 0})

    with _lock:
        cart = _carts.setdefault(session_id, {})
        if quantity <= 0:
            cart.pop(product_id, None)
        else:
            cart[product_id] = quantity
        cart_count = sum(cart.values())

    return jsonify({"message": "Cart updated", "cart_count": cart_count})


@app.route('/api/clear_cart', methods=['POST'])
def clear_cart():
    data = request.get_json() or {}
    session_id = data.get('session_id', '').strip()
    if session_id:
        with _lock:
            _carts[session_id] = {}
    return jsonify({"message": "Cart cleared"})


# ------------------------------------------------------------------ #
#  Checkout
# ------------------------------------------------------------------ #

@app.route('/api/checkout', methods=['POST'])
def checkout():
    data = request.get_json() or {}
    session_id = data.get('session_id', '').strip()

    if not session_id:
        return jsonify({"error": "session_id required"}), 400

    with _lock:
        cart_items = dict(_carts.get(session_id, {}))

    if not cart_items:
        return jsonify({"error": "Cart is empty"}), 400

    items = []
    total = 0
    for pid, qty in cart_items.items():
        product = next((p for p in PRODUCTS if p['id'] == int(pid)), None)
        if product:
            item_total = product['price'] * qty
            total += item_total
            items.append({"name": product['name'], "quantity": qty,
                          "price": product['price'], "item_total": item_total,
                          "image": product['image']})

    transaction_id = f"SC-{uuid.uuid4().hex[:8].upper()}"
    timestamp = datetime.now().isoformat()

    n_items = sum(int(v) for v in cart_items.values())
    raw_time_seconds = data.get('time_spent_seconds', None)
    if raw_time_seconds and isinstance(raw_time_seconds, (int, float)) and raw_time_seconds > 0:
        real_minutes = raw_time_seconds / 60.0
        realistic_floor = max(5.0, min(n_items * 1.2, 40.0))
        time_spent = round(max(real_minutes, realistic_floor), 2)
    else:
        time_spent = round(max(5.0, n_items * random.uniform(1.0, 2.5)), 1)

    fraud_explanation = fraud_detector.explain(n_items, total, time_spent)
    fraud_score = fraud_explanation['fraud_score']
    rl_result = rl_agent.decide(n_items, time_spent, fraud_score)

    qr_data = {
        "transaction_id": transaction_id,
        "total": round(total, 2),
        "items_count": n_items,
        "timestamp": timestamp,
        "status": "paid"
    }
    qr_image = generate_qr(qr_data)

    tx_doc = {
        'session_id': session_id,
        'transaction_id': transaction_id,
        'items': items,
        'total': round(total, 2),
        'timestamp': timestamp,
        'time_spent': time_spent,
        'fraud_score': fraud_score,
        'fraud_explanation': fraud_explanation,
        'rl_decision': rl_result['action'],
        'trust_score': rl_result['trust_score'],
        'status': 'paid'
    }
    with _lock:
        _transactions.insert(0, tx_doc)
        _carts[session_id] = {}

    return jsonify({
        "transaction_id": transaction_id,
        "items": items,
        "total": round(total, 2),
        "timestamp": timestamp,
        "time_spent": time_spent,
        "qr_code": qr_image,
        "fraud_score": fraud_score,
        "fraud_explanation": fraud_explanation,
        "rl_decision": rl_result,
        "status": "paid"
    })


# ------------------------------------------------------------------ #
#  AI Endpoints
# ------------------------------------------------------------------ #

@app.route('/api/fraud_check', methods=['POST'])
def fraud_check():
    data = request.get_json()
    explanation = fraud_detector.explain(
        data.get('number_of_items', 1),
        data.get('total_amount', 0),
        data.get('time_spent', 10)
    )
    return jsonify({
        "fraud_score": explanation['fraud_score'],
        "is_suspicious": explanation['fraud_score'] > 0.5,
        "threshold": 0.5,
        "explanation": explanation
    })


@app.route('/api/rl_decision', methods=['POST'])
def rl_decision():
    data = request.get_json()
    result = rl_agent.decide(
        data.get('number_of_items', 1),
        data.get('time_spent', 10),
        data.get('fraud_score', 0.1)
    )
    return jsonify(result)


@app.route('/api/verify_exit', methods=['POST'])
def verify_exit():
    data = request.get_json()
    transaction_id = data.get('transaction_id', '')

    with _lock:
        tx = next((t for t in _transactions if t['transaction_id'] == transaction_id), None)

    if not tx:
        return jsonify({"valid": False, "message": "Transaction not found", "decision": "Verification Required"}), 404

    is_allowed = tx['rl_decision'] == 'allow_exit'
    return jsonify({
        "valid": True,
        "transaction_id": tx['transaction_id'],
        "total": tx['total'],
        "fraud_score": tx['fraud_score'],
        "rl_decision": tx['rl_decision'],
        "trust_score": tx['trust_score'],
        "decision": "Exit Allowed" if is_allowed else "Verification Required",
        "allowed": is_allowed
    })


@app.route('/api/analytics', methods=['GET'])
def analytics():
    session_id = request.args.get('session_id', '').strip()
    with _lock:
        if session_id:
            txs = [t for t in _transactions if t.get('session_id') == session_id]
        else:
            txs = list(_transactions)

    if not txs:
        return jsonify({
            "total_transactions": 0, "total_revenue": 0,
            "avg_cart_value": 0, "flagged_percentage": 0,
            "avg_fraud_score": 0, "recent_transactions": []
        })

    total = len(txs)
    revenue = sum(t['total'] for t in txs)
    flagged = sum(1 for t in txs if t['rl_decision'] == 'flag_for_check')
    avg_fraud = sum(t.get('fraud_score', 0) for t in txs) / max(total, 1)

    recent = []
    for t in txs[:10]:
        recent.append({
            'transaction_id': t['transaction_id'],
            'total': t['total'],
            'fraud_score': t.get('fraud_score', 0),
            'rl_decision': t.get('rl_decision', ''),
            'trust_score': t.get('trust_score', 0),
            'timestamp': t.get('timestamp', '')
        })

    return jsonify({
        "total_transactions": total,
        "total_revenue": round(revenue, 2),
        "avg_cart_value": round(revenue / total, 2),
        "flagged_percentage": round(flagged / total * 100, 1),
        "avg_fraud_score": round(avg_fraud, 4),
        "recent_transactions": recent
    })


@app.route('/api/orders', methods=['GET'])
def get_orders():
    session_id = request.args.get('session_id', '').strip()
    with _lock:
        if session_id:
            txs = [t for t in _transactions if t.get('session_id') == session_id][:20]
        else:
            txs = list(_transactions[:20])

    orders = []
    for t in txs:
        orders.append({
            'transaction_id': t['transaction_id'],
            'items': t.get('items', []),
            'total': t['total'],
            'timestamp': t.get('timestamp', ''),
            'status': t.get('status', 'paid'),
            'fraud_score': t.get('fraud_score', 0),
            'rl_decision': t.get('rl_decision', '')
        })
    return jsonify({"orders": orders})


# ------------------------------------------------------------------ #
#  Serve React SPA (catch-all for client-side routing)
# ------------------------------------------------------------------ #
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_react(path):
    """Serve the built React app for all non-API routes."""
    if path and os.path.exists(os.path.join(STATIC_DIR, path)):
        return send_from_directory(STATIC_DIR, path)
    index_path = os.path.join(STATIC_DIR, 'index.html')
    if os.path.exists(index_path):
        return send_file(index_path)
    return jsonify({'message': 'SmartCart AI API is running. Frontend not built yet.'}), 200


# ------------------------------------------------------------------ #
#  Run
# ------------------------------------------------------------------ #
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 7860))
    app.run(debug=False, host='0.0.0.0', port=port)
