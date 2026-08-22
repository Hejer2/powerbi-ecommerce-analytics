import os
from pathlib import Path
"""
Apex Retail Group - Synthetic Data Generation Script (Calibrated & Audited)
Phase 3: Production-Grade RAW CSV Dataset Generator
"""

import csv
import random
import datetime
from collections import defaultdict

# Fixed seed for deterministic, reproducible results
random.seed(101)

DATA_DIR = os.path.join(str(Path(__file__).resolve().parent.parent), "data", "raw")

print("Starting Calibrated Phase 3 Synthetic Data Generation...")

# ==============================================================================
# 1. GENERATE DIM_DATE (2023-01-01 to 2025-12-31 = 1,096 continuous days)
# ==============================================================================
print("1/7 Generating DimDate...")
start_date = datetime.date(2023, 1, 1)
end_date = datetime.date(2025, 12, 31)
date_records = []

curr = start_date
while curr <= end_date:
    date_key = int(curr.strftime("%Y%m%d"))
    full_date = curr.strftime("%Y-%m-%d")
    year = curr.year
    quarter = (curr.month - 1) // 3 + 1
    year_quarter = f"{year}-Q{quarter}"
    month_num = curr.month
    month_name = curr.strftime("%B")
    month_year = curr.strftime("%b %Y")
    day_of_month = curr.day
    day_of_week_num = curr.isoweekday()  # 1=Monday, 7=Sunday
    day_of_week_name = curr.strftime("%A")
    is_weekend = (day_of_week_num >= 6)
    
    date_records.append({
        "DateKey": date_key,
        "FullDate": full_date,
        "Year": year,
        "YearQuarter": year_quarter,
        "Quarter": quarter,
        "MonthNumber": month_num,
        "MonthName": month_name,
        "MonthYear": month_year,
        "DayOfMonth": day_of_month,
        "DayOfWeekNumber": day_of_week_num,
        "DayOfWeekName": day_of_week_name,
        "IsWeekend": is_weekend
    })
    curr += datetime.timedelta(days=1)

with open(os.path.join(DATA_DIR, "raw_dim_date.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(date_records[0].keys()))
    writer.writeheader()
    writer.writerows(date_records)
print(f"   -> Created raw_dim_date.csv with {len(date_records)} rows.")

# ==============================================================================
# 2. GENERATE DIM_LOCATION (50 Geographic Cities/Postal Codes)
# ==============================================================================
print("2/7 Generating DimLocation...")
location_master = [
    # USA (North America)
    ("LOC-001", "New York", "New York", "United States", "North America", "10001"),
    ("LOC-002", "Los Angeles", "California", "United States", "North America", "90001"),
    ("LOC-003", "Chicago", "Illinois", "United States", "North America", "60601"),
    ("LOC-004", "Houston", "Texas", "United States", "North America", "77001"),
    ("LOC-005", "Phoenix", "Arizona", "United States", "North America", "85001"),
    ("LOC-006", "Philadelphia", "Pennsylvania", "United States", "North America", "19101"),
    ("LOC-007", "San Antonio", "Texas", "United States", "North America", "78201"),
    ("LOC-008", "San Diego", "California", "United States", "North America", "92101"),
    ("LOC-009", "Dallas", "Texas", "United States", "North America", "75201"),
    ("LOC-010", "San Jose", "California", "United States", "North America", "95101"),
    ("LOC-011", "Austin", "Texas", "United States", "North America", "73301"),
    ("LOC-012", "Seattle", "Washington", "United States", "North America", "98101"),
    ("LOC-013", "Denver", "Colorado", "United States", "North America", "80201"),
    ("LOC-014", "Boston", "Massachusetts", "United States", "North America", "02101"),
    ("LOC-015", "Miami", "Florida", "United States", "North America", "33101"),
    ("LOC-016", "Atlanta", "Georgia", "United States", "North America", "30301"),
    ("LOC-017", "San Francisco", "California", "United States", "North America", "94101"),
    
    # Canada (North America)
    ("LOC-018", "Toronto", "Ontario", "Canada", "North America", "M5H 2N2"),
    ("LOC-019", "Montreal", "Quebec", "Canada", "North America", "H2Y 1C6"),
    ("LOC-020", "Vancouver", "British Columbia", "Canada", "North America", "V6B 1A1"),
    ("LOC-021", "Calgary", "Alberta", "Canada", "North America", "T2P 1J9"),
    ("LOC-022", "Ottawa", "Ontario", "Canada", "North America", "K1P 1J1"),
    
    # United Kingdom (Europe)
    ("LOC-023", "London", "Greater London", "United Kingdom", "Europe", "EC1A 1BB"),
    ("LOC-024", "Manchester", "Greater Manchester", "United Kingdom", "Europe", "M1 1AE"),
    ("LOC-025", "Birmingham", "West Midlands", "United Kingdom", "Europe", "B1 1AA"),
    ("LOC-026", "Leeds", "West Yorkshire", "United Kingdom", "Europe", "LS1 1UR"),
    ("LOC-027", "Glasgow", "Scotland", "United Kingdom", "Europe", "G1 1XQ"),
    ("LOC-028", "Edinburgh", "Scotland", "United Kingdom", "Europe", "EH1 1YZ"),
    ("LOC-029", "Bristol", "Bristol", "United Kingdom", "Europe", "BS1 1AA"),
    
    # Germany (Europe)
    ("LOC-030", "Berlin", "Berlin", "Germany", "Europe", "10115"),
    ("LOC-031", "Munich", "Bavaria", "Germany", "Europe", "80331"),
    ("LOC-032", "Hamburg", "Hamburg", "Germany", "Europe", "20095"),
    ("LOC-033", "Frankfurt", "Hesse", "Germany", "Europe", "60311"),
    ("LOC-034", "Cologne", "North Rhine-Westphalia", "Germany", "Europe", "50667"),
    ("LOC-035", "Stuttgart", "Baden-Wurttemberg", "Germany", "Europe", "70173"),
    ("LOC-036", "Dusseldorf", "North Rhine-Westphalia", "Germany", "Europe", "40213"),
    
    # France (Europe)
    ("LOC-037", "Paris", "Ile-de-France", "France", "Europe", "75001"),
    ("LOC-038", "Lyon", "Auvergne-Rhone-Alpes", "France", "Europe", "69001"),
    ("LOC-039", "Marseille", "Provence-Alpes-Cote d Azur", "France", "Europe", "13001"),
    ("LOC-040", "Toulouse", "Occitanie", "France", "Europe", "31000"),
    ("LOC-041", "Nice", "Provence-Alpes-Cote d Azur", "France", "Europe", "06000"),
    ("LOC-042", "Nantes", "Pays de la Loire", "France", "Europe", "44000"),
    ("LOC-043", "Bordeaux", "Nouvelle-Aquitaine", "France", "Europe", "33000"),
    
    # Netherlands (Europe)
    ("LOC-044", "Amsterdam", "North Holland", "Netherlands", "Europe", "1012 JS"),
    ("LOC-045", "Rotterdam", "South Holland", "Netherlands", "Europe", "3011 AA"),
    ("LOC-046", "The Hague", "South Holland", "Netherlands", "Europe", "2511 AA"),
    ("LOC-047", "Utrecht", "Utrecht", "Netherlands", "Europe", "3511 AA"),
    ("LOC-048", "Eindhoven", "North Brabant", "Netherlands", "Europe", "5611 AA"),
    ("LOC-049", "Groningen", "Groningen", "Netherlands", "Europe", "9712 AA"),
    ("LOC-050", "Tilburg", "North Brabant", "Netherlands", "Europe", "5038 AA")
]

location_records = []
for idx, loc in enumerate(location_master, start=1):
    loc_id, city, state, country, region, postal = loc
    city_raw = city + " " if random.random() < 0.05 else city
    
    location_records.append({
        "LocationKey": idx,
        "LocationID": loc_id,
        "City": city_raw,
        "StateProvince": state,
        "Country": country,
        "Region": region,
        "PostalCode": postal
    })

with open(os.path.join(DATA_DIR, "raw_dim_location.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(location_records[0].keys()))
    writer.writeheader()
    writer.writerows(location_records)
print(f"   -> Created raw_dim_location.csv with {len(location_records)} rows.")

# ==============================================================================
# 3. GENERATE DIM_SALES_CHANNEL & DIM_PAYMENT_METHOD
# ==============================================================================
print("3/7 Generating DimSalesChannel & DimPaymentMethod...")
channels = [
    {"ChannelKey": 1, "ChannelID": "CH-01", "ChannelName": "Website", "ChannelType": "Direct B2C"},
    {"ChannelKey": 2, "ChannelID": "CH-02", "ChannelName": "Mobile App", "ChannelType": "Direct B2C"},
    {"ChannelKey": 3, "ChannelID": "CH-03", "ChannelName": "B2B Wholesale", "ChannelType": "B2B"},
    {"ChannelKey": 4, "ChannelID": "CH-04", "ChannelName": "Affiliate", "ChannelType": "Partner/Indirect"}
]
with open(os.path.join(DATA_DIR, "raw_dim_sales_channel.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(channels[0].keys()))
    writer.writeheader()
    writer.writerows(channels)

payment_methods = [
    {"PaymentMethodKey": 1, "PaymentMethodID": "PM-01", "PaymentMethodName": "Credit Card", "PaymentCategory": "Card"},
    {"PaymentMethodKey": 2, "PaymentMethodID": "PM-02", "PaymentMethodName": "Debit Card", "PaymentCategory": "Card"},
    {"PaymentMethodKey": 3, "PaymentMethodID": "PM-03", "PaymentMethodName": "PayPal", "PaymentCategory": "Digital Wallet"},
    {"PaymentMethodKey": 4, "PaymentMethodID": "PM-04", "PaymentMethodName": "Buy Now Pay Later (Klarna)", "PaymentCategory": "Financing/BNPL"},
    {"PaymentMethodKey": 5, "PaymentMethodID": "PM-05", "PaymentMethodName": "Bank Transfer", "PaymentCategory": "Direct Bank"}
]
with open(os.path.join(DATA_DIR, "raw_dim_payment_method.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(payment_methods[0].keys()))
    writer.writeheader()
    writer.writerows(payment_methods)
print(f"   -> Created raw_dim_sales_channel.csv (4) and raw_dim_payment_method.csv (5).")

# ==============================================================================
# 4. GENERATE DIM_PRODUCT (80 Products across 4 Core Categories)
# ==============================================================================
print("4/7 Generating DimProduct...")
categories_spec = {
    "Consumer Electronics": {
        "Audio": [("Wireless Noise-Cancelling Headphones", 65.0, 129.99, "ApexSound"),
                  ("True Wireless Earbuds Pro", 45.0, 89.99, "ApexSound"),
                  ("Portable Bluetooth Speaker", 30.0, 59.99, "ApexSound"),
                  ("Hi-Fi Soundbar System", 110.0, 219.99, "AuraSound"),
                  ("Studio Monitor Headphones", 80.0, 159.99, "AuraSound")],
        "Smart Home": [("Smart Wi-Fi Security Camera", 35.0, 69.99, "HomeVibe"),
                       ("Smart LED Ambient Light Strip", 15.0, 34.99, "LuminHome"),
                       ("Smart Thermostat Control Hub", 75.0, 149.99, "LuminHome"),
                       ("Smart Video Doorbell HD", 55.0, 119.99, "HomeVibe"),
                       ("Smart Plug 4-Pack", 18.0, 39.99, "LuminHome")],
        "Accessories": [("Fast Wireless Charging Stand 3-in-1", 20.0, 44.99, "TechPro"),
                        ("USB-C Multi-Port Docking Station", 38.0, 79.99, "TechPro"),
                        ("MagSafe Power Bank 10000mAh", 22.0, 49.99, "TechPro"),
                        ("Braided High-Speed HDMI 2.1 Cable", 8.0, 19.99, "TechPro"),
                        ("Ergonomic Vertical Wireless Mouse", 25.0, 54.99, "TechPro")],
        "Wearables": [("Apex Fitness Tracker Band", 28.0, 59.99, "FitPulse"),
                      ("Pro GPS Smartwatch Active", 95.0, 199.99, "FitPulse"),
                      ("Smart Sleep Monitoring Ring", 85.0, 179.99, "FitPulse"),
                      ("Heart Rate Chest Sensor Strap", 30.0, 64.99, "FitPulse"),
                      ("Rugged Outdoor Explorer Smartwatch", 140.0, 289.99, "FitPulse")]
    },
    "Home & Living": {
        "Kitchenware": [("Stainless Steel Chef Knife Set 6-Piece", 40.0, 89.99, "ChefMaster"),
                        ("Digital Air Fryer XL 5.8Qt", 50.0, 109.99, "ChefMaster"),
                        ("Pour-Over Gooseneck Electric Kettle", 32.0, 69.99, "NordicLiving"),
                        ("Non-Stick Ceramic Frying Pan 10-Inch", 22.0, 49.99, "ChefMaster"),
                        ("Cast Iron Dutch Oven 6-Quart", 48.0, 99.99, "NordicLiving")],
        "Lighting": [("Modern Arc Floor Lamp Brushed Steel", 55.0, 129.99, "LuminHome"),
                     ("Minimalist Dimmable Desk Lamp", 24.0, 54.99, "LuminHome"),
                     ("Pendant Glass Ceiling Fixture", 42.0, 89.99, "NordicLiving"),
                     ("Solar Outdoor Pathway Lights 6-Pack", 20.0, 45.99, "LuminHome"),
                     ("Under-Cabinet Motion Sensor LED Bar", 14.0, 32.99, "LuminHome")],
        "Home Decor": [("Handwoven Textured Wool Area Rug 5x7", 70.0, 169.99, "NordicLiving"),
                       ("Modern Geometric Ceramic Vase Set", 18.0, 42.99, "AuraDecor"),
                       ("Framed Abstract Canvas Wall Art 3-Piece", 45.0, 99.99, "AuraDecor"),
                       ("Velvet Accent Throw Pillow Set of 2", 12.0, 29.99, "AuraDecor"),
                       ("Aromatherapy Ultrasonic Diffuser", 16.0, 39.99, "AuraDecor")],
        "Organization": [("Bamboo Drawer Divider Organizers 4-Pack", 10.0, 24.99, "CleanSpace"),
                         ("Heavy-Duty Garment Storage Rack", 35.0, 79.99, "CleanSpace"),
                         ("Stackable Clear Shoe Box Containers 6-Pack", 22.0, 49.99, "CleanSpace"),
                         ("Rotating 2-Tier Lazy Susan Organizer", 12.0, 27.99, "CleanSpace"),
                         ("Collapsible Linen Storage Bins 3-Pack", 15.0, 34.99, "CleanSpace")]
    },
    "Apparel & Footwear": {
        "Men's Apparel": [("Classic Oxford Cotton Button-Down Shirt", 18.0, 44.99, "UrbanStyle"),
                          ("Slim-Fit Stretch Chino Pants", 22.0, 54.99, "UrbanStyle"),
                          ("Merino Wool Crewneck Sweater", 38.0, 89.99, "NordicWear"),
                          ("Waterproof Windbreaker Rain Jacket", 42.0, 99.99, "PeakGear"),
                          ("Premium Pima Cotton T-Shirt 3-Pack", 16.0, 39.99, "UrbanStyle")],
        "Women's Apparel": [("High-Waisted Seamless Yoga Leggings", 16.0, 42.99, "UrbanStyle"),
                            ("Oversized Knit Cardigan Sweater", 28.0, 69.99, "NordicWear"),
                            ("Breathable Linen Wrap Summer Dress", 26.0, 64.99, "UrbanStyle"),
                            ("Tailored Double-Breasted Blazer", 48.0, 119.99, "UrbanStyle"),
                            ("Relaxed Fit Fleece Hoodie Pullover", 20.0, 49.99, "UrbanStyle")],
        "Athleisure": [("Moisture-Wicking Athletic Running Shorts", 12.0, 29.99, "FitPulse"),
                       ("Compression Training Long-Sleeve Shirt", 15.0, 36.99, "FitPulse"),
                       ("Lightweight Running Performance Cap", 8.0, 21.99, "FitPulse"),
                       ("Thermal Fleece Jogger Sweatpants", 22.0, 52.99, "FitPulse"),
                       ("Padded Sports Bra High-Impact", 14.0, 34.99, "FitPulse")],
        "Outdoor Gear": [("Waterproof Trail Hiking Boots", 55.0, 139.99, "PeakGear"),
                         ("Packable Down Camping Blanket", 32.0, 74.99, "PeakGear"),
                         ("Ultra-Lightweight 35L Daypack Backpack", 28.0, 69.99, "PeakGear"),
                         ("Trekking Poles Ergonomic Aluminum Pair", 18.0, 44.99, "PeakGear"),
                         ("Insulated Stainless Steel Flask 32oz", 12.0, 29.99, "PeakGear")]
    },
    "Health & Personal Care": {
        "Grooming": [("Precision Beard & Hair Trimmer Kit", 24.0, 54.99, "PureGroom"),
                     ("Electric Sonic Toothbrush with 4 Heads", 30.0, 69.99, "PureGroom"),
                     ("Safety Razor Stainless Steel Shaving Set", 16.0, 39.99, "PureGroom"),
                     ("Ionic Tourmaline Hair Dryer 1875W", 35.0, 79.99, "PureGroom"),
                     ("Professional Ceramic Hair Straightener", 32.0, 74.99, "PureGroom")],
        "Wellness": [("Deep Tissue Percussion Massage Gun", 45.0, 109.99, "VitalCare"),
                     ("Acupressure Mat & Pillow Neck Reliever", 14.0, 34.99, "VitalCare"),
                     ("Weighted Sleep Blanket 15lbs", 38.0, 84.99, "VitalCare"),
                     ("Foot Reflexology Heated Massager", 40.0, 94.99, "VitalCare"),
                     ("Ergonomic Memory Foam Cervical Pillow", 20.0, 49.99, "VitalCare")],
        "Nutrition": [("Plant-Based Organic Protein Powder 2lb", 18.0, 39.99, "NutriPure"),
                      ("Daily Multivitamin & Mineral Gummies 120ct", 10.0, 24.99, "NutriPure"),
                      ("High-Potency Omega-3 Fish Oil 120ct", 12.0, 28.99, "NutriPure"),
                      ("Organic Hydration Electrolyte Powder 30-Pk", 11.0, 26.99, "NutriPure"),
                      ("Organic Ashwagandha & Stress Support 60ct", 9.0, 22.99, "NutriPure")],
        "Skincare": [("Hydrating Hyaluronic Acid Serum 2oz", 12.0, 29.99, "PureSkin"),
                     ("Vitamin C Brightening Facial Moisturizer", 14.0, 34.99, "PureSkin"),
                     ("Mineral Sunscreen SPF 50 Broad Spectrum", 10.0, 24.99, "PureSkin"),
                     ("Gentle Exfoliating Cleanser Gel 6oz", 9.0, 21.99, "PureSkin"),
                     ("Overnight Retinol Repair Night Cream 1.7oz", 16.0, 39.99, "PureSkin")]
    }
}

product_records = []
p_key = 1
for cat, subcats in categories_spec.items():
    for subcat, items in subcats.items():
        for item in items:
            name, cost, price, brand = item
            sku = f"{cat[:4].upper()}-{subcat[:3].upper()}-{p_key:03d}"
            prod_id = f"PROD-{p_key:04d}"
            tier = "Budget" if price < 50 else ("Mid-Range" if price <= 150 else "Premium")
            cat_raw = cat.lower() if random.random() < 0.05 else cat
            
            product_records.append({
                "ProductKey": p_key,
                "ProductID": prod_id,
                "SKU": sku,
                "ProductName": name,
                "Category": cat_raw,
                "Subcategory": subcat,
                "Brand": brand,
                "UnitCost": cost,
                "StandardUnitPrice": price,
                "PriceTier": tier
            })
            p_key += 1

with open(os.path.join(DATA_DIR, "raw_dim_product.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(product_records[0].keys()))
    writer.writeheader()
    writer.writerows(product_records)
print(f"   -> Created raw_dim_product.csv with {len(product_records)} rows.")

# ==============================================================================
# 5. GENERATE DIM_CUSTOMER (10,000 Accounts)
# ==============================================================================
print("5/7 Generating DimCustomer (10,000 Accounts)...")
first_names_f = ["Emma", "Olivia", "Sophia", "Ava", "Isabella", "Mia", "Amelia", "Harper", "Evelyn", "Abigail",
                 "Emily", "Ella", "Elizabeth", "Camila", "Luna", "Sofia", "Avery", "Mila", "Aria", "Chloe",
                 "Layla", "Grace", "Zoey", "Penelope", "Riley", "Victoria", "Nora", "Lily", "Eleanor", "Hannah"]
first_names_m = ["Liam", "Noah", "Oliver", "James", "Elijah", "William", "Henry", "Lucas", "Benjamin", "Theodore",
                 "Mateo", "Levi", "Sebastian", "Daniel", "Jack", "Alexander", "Owen", "Asher", "Samuel", "Ethan",
                 "Leo", "Jackson", "Mason", "Ezra", "John", "Hudson", "Luca", "David", "Joseph", "Luke"]
last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez",
              "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin",
              "Lee", "Perez", "Thompson", "White", "Harris", "Sanchez", "Clark", "Ramirez", "Lewis", "Robinson",
              "Walker", "Young", "Allen", "King", "Wright", "Scott", "Torres", "Nguyen", "Hill", "Flores",
              "Green", "Adams", "Nelson", "Baker", "Hall", "Rivera", "Campbell", "Mitchell", "Carter", "Roberts"]

customer_records = []
customer_type_map = {}

reg_start = datetime.date(2022, 6, 1)
reg_end = datetime.date(2025, 6, 1)
total_days_reg = (reg_end - reg_start).days

for c_key in range(1, 10001):
    c_id = f"CUST-{c_key:05d}"
    gender = "Female" if random.random() < 0.51 else "Male"
    first = random.choice(first_names_f) if gender == "Female" else random.choice(first_names_m)
    last = random.choice(last_names)
    full_name = f"{first} {last}"
    
    # 95% B2C, 5% B2B
    cust_type = "B2C" if random.random() < 0.95 else "B2B"
    customer_type_map[c_key] = cust_type
    
    age = random.randint(18, 72)
    if age <= 24: age_group = "18-24"
    elif age <= 34: age_group = "25-34"
    elif age <= 44: age_group = "35-44"
    elif age <= 54: age_group = "45-54"
    else: age_group = "55+"
    
    email = f"{first.lower()}.{last.lower()}{c_key % 999}@example.com"
    
    reg_days = random.randint(0, total_days_reg)
    reg_date = reg_start + datetime.timedelta(days=reg_days)
    
    first_raw = first + (" " if random.random() < 0.04 else "")
    email_raw = email if random.random() > 0.03 else email.upper()
    reg_date_raw = reg_date.strftime("%Y-%m-%d") if random.random() > 0.08 else reg_date.strftime("%Y/%m/%d")
    
    customer_records.append({
        "CustomerKey": c_key,
        "CustomerID": c_id,
        "FirstName": first_raw,
        "LastName": last,
        "FullName": full_name,
        "Email": email_raw,
        "Gender": gender,
        "Age": age,
        "AgeGroup": age_group,
        "CustomerType": cust_type,
        "RegistrationDate": reg_date_raw
    })

with open(os.path.join(DATA_DIR, "raw_dim_customer.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(customer_records[0].keys()))
    writer.writeheader()
    writer.writerows(customer_records)
print(f"   -> Created raw_dim_customer.csv with {len(customer_records)} rows.")

# ==============================================================================
# 6. GENERATE FACT_SALES (~68,000 Order Lines, Calibrated Repeat Rate ~35.3%)
# ==============================================================================
print("6/7 Generating FactSales...")

all_customers = list(range(1, 10001))
random.shuffle(all_customers)

repeat_customers = all_customers[:3000]
one_time_customers = all_customers[3000:8500]

order_customer_assignments = []
for c in one_time_customers:
    order_customer_assignments.append(c)

for c in repeat_customers:
    order_cnt = random.choices([4, 6, 8, 10, 12, 14, 16, 18, 20], weights=[0.14, 0.18, 0.20, 0.16, 0.12, 0.08, 0.05, 0.04, 0.03], k=1)[0]
    for _ in range(order_cnt):
        order_customer_assignments.append(c)

random.shuffle(order_customer_assignments)
total_orders = len(order_customer_assignments)
print(f"   -> Total Orders to Process: {total_orders}")

product_lookup = {}
for p in product_records:
    product_lookup[p["ProductKey"]] = {
        "UnitCost": float(p["UnitCost"]),
        "StandardUnitPrice": float(p["StandardUnitPrice"]),
        "Category": p["Category"].strip().title()
    }

sales_records = []
sales_key = 1
order_counter = 10001

all_date_keys = [d["DateKey"] for d in date_records]
date_weights = []
for d in date_records:
    m = d["MonthNumber"]
    y = d["Year"]
    yw = 1.0 if y == 2023 else (1.32 if y == 2024 else 1.65)
    mw = 1.6 if m in [11, 12] else (1.2 if m in [5, 6, 9] else 1.0)
    ww = 1.25 if d["IsWeekend"] else 1.0
    date_weights.append(yw * mw * ww)

total_w = sum(date_weights)
date_weights_norm = [w / total_w for w in date_weights]

discount_choices = [0.0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30]
discount_weights = [0.55, 0.15, 0.14, 0.09, 0.04, 0.02, 0.01]

completed_sales_for_returns = []

for o_idx, c_key in enumerate(order_customer_assignments):
    order_id = f"ORD-{order_counter}"
    order_counter += 1
    
    c_type = customer_type_map[c_key]
    date_key = random.choices(all_date_keys, weights=date_weights_norm, k=1)[0]
    
    if c_type == "B2B":
        channel_key = 3 # B2B Wholesale
        payment_key = random.choice([1, 5])
        shipping_loc_key = random.randint(1, 50)
        num_lines = random.randint(2, 5)
    else:
        ch_r = random.random()
        if ch_r < 0.42: channel_key = 1 # Website
        elif ch_r < 0.80: channel_key = 2 # Mobile App
        else: channel_key = 4 # Affiliate
        
        payment_key = random.choices([1, 2, 3, 4], weights=[0.42, 0.20, 0.23, 0.15], k=1)[0]
        shipping_loc_key = random.randint(1, 50)
        num_lines = random.choices([1, 2, 3, 4], weights=[0.50, 0.31, 0.14, 0.05], k=1)[0]

    # RAW Order Status: 94% Completed, 3.5% Cancelled, 2.5% Processing
    status_r = random.random()
    if status_r < 0.94:
        order_status = "Completed"
    elif status_r < 0.975:
        order_status = "Cancelled"
    else:
        order_status = "Processing"

    selected_products = random.sample(list(product_lookup.keys()), num_lines)
    
    for line_num, prod_key in enumerate(selected_products, start=1):
        p_info = product_lookup[prod_key]
        
        price_var = random.uniform(0.96, 1.04)
        cost_var = random.uniform(0.97, 1.03)
        unit_price = round(p_info["StandardUnitPrice"] * price_var, 2)
        unit_cost = round(p_info["UnitCost"] * cost_var, 2)
        
        if c_type == "B2B":
            quantity = random.randint(4, 12)
        else:
            quantity = random.choices([1, 2, 3, 4], weights=[0.72, 0.20, 0.06, 0.02], k=1)[0]
            
        month_val = int(str(date_key)[4:6])
        if month_val in [11, 12]:
            disc_rate = random.choices(discount_choices, weights=[0.40, 0.18, 0.18, 0.13, 0.06, 0.03, 0.02], k=1)[0]
        else:
            disc_rate = random.choices(discount_choices, weights=discount_weights, k=1)[0]
            
        gross_rev = round(quantity * unit_price, 2)
        disc_amt = round(gross_rev * disc_rate, 2)
        net_rev = round(gross_rev - disc_amt, 2)
        cogs = round(quantity * unit_cost, 2)
        gross_profit = round(net_rev - cogs, 2)
        
        order_id_raw = order_id if random.random() > 0.02 else order_id + " "
        
        row_dict = {
            "SalesKey": sales_key,
            "OrderID": order_id_raw,
            "OrderLineNumber": line_num,
            "OrderDateKey": date_key,
            "CustomerKey": c_key,
            "ProductKey": prod_key,
            "ShippingLocationKey": shipping_loc_key,
            "ChannelKey": channel_key,
            "PaymentMethodKey": payment_key,
            "Quantity": quantity,
            "UnitPrice": unit_price,
            "UnitCost": unit_cost,
            "DiscountRate": disc_rate,
            "GrossRevenue": gross_rev,
            "DiscountAmount": disc_amt,
            "NetRevenue": net_rev,
            "COGS": cogs,
            "GrossProfit": gross_profit,
            "OrderStatus": order_status
        }
        sales_records.append(row_dict)
        
        # Only completed sales with order date <= 2025-12-05 are eligible for returns to guarantee ReturnDate <= 2025-12-31 and strictly ReturnDate > OrderDate
        order_dt = datetime.datetime.strptime(str(date_key), "%Y%m%d").date()
        if order_status == "Completed" and order_dt <= datetime.date(2025, 12, 5):
            completed_sales_for_returns.append({
                "SalesKey": sales_key,
                "OrderID": order_id.strip(),
                "OrderDateKey": date_key,
                "CustomerKey": c_key,
                "ProductKey": prod_key,
                "ShippingLocationKey": shipping_loc_key,
                "ChannelKey": channel_key,
                "Quantity": quantity,
                "UnitPrice": unit_price,
                "DiscountRate": disc_rate
            })
            
        sales_key += 1

with open(os.path.join(DATA_DIR, "raw_fact_sales.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(sales_records[0].keys()))
    writer.writeheader()
    writer.writerows(sales_records)
print(f"   -> Created raw_fact_sales.csv with {len(sales_records)} rows.")

# ==============================================================================
# 7. GENERATE FACT_RETURNS (~7.2% return rate)
# ==============================================================================
print("7/7 Generating FactReturns...")
num_returns = int(len(completed_sales_for_returns) * 0.075)
selected_return_sales = random.sample(completed_sales_for_returns, num_returns)

return_reasons = [
    "Defective/Damaged",
    "Size/Fit Issue",
    "Buyer Remorse",
    "Wrong Item Shipped",
    "Late Delivery"
]
return_reason_weights = [0.28, 0.32, 0.18, 0.12, 0.10]

return_records = []
return_key = 1
return_id_counter = 5001
returned_qty_tracker = defaultdict(int)

for s in selected_return_sales:
    orig_order_id = s["OrderID"]
    p_key = s["ProductKey"]
    orig_qty = s["Quantity"]
    pair_key = (orig_order_id, p_key)
    
    max_returnable = orig_qty - returned_qty_tracker[pair_key]
    if max_returnable <= 0:
        continue
        
    return_qty = 1 if max_returnable == 1 else random.randint(1, min(max_returnable, max(1, orig_qty // 2)))
    returned_qty_tracker[pair_key] += return_qty
    
    order_dt = datetime.datetime.strptime(str(s["OrderDateKey"]), "%Y%m%d").date()
    days_lag = random.randint(3, 25)
    return_dt = order_dt + datetime.timedelta(days=days_lag)
    return_date_key = int(return_dt.strftime("%Y%m%d"))
    
    net_unit_price = s["UnitPrice"] * (1.0 - s["DiscountRate"])
    refund_amt = round(return_qty * net_unit_price, 2)
    
    reason = random.choices(return_reasons, weights=return_reason_weights, k=1)[0]
    return_id = f"RET-{return_id_counter}"
    return_id_counter += 1
    
    return_records.append({
        "ReturnKey": return_key,
        "ReturnID": return_id,
        "OrderID": orig_order_id,
        "ReturnDateKey": return_date_key,
        "CustomerKey": s["CustomerKey"],
        "ProductKey": s["ProductKey"],
        "ShippingLocationKey": s["ShippingLocationKey"],
        "ChannelKey": s["ChannelKey"],
        "ReturnQuantity": return_qty,
        "RefundAmount": refund_amt,
        "ReturnReason": reason
    })
    return_key += 1

with open(os.path.join(DATA_DIR, "raw_fact_returns.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(return_records[0].keys()))
    writer.writeheader()
    writer.writerows(return_records)
print(f"   -> Created raw_fact_returns.csv with {len(return_records)} rows.")

print("\nPhase 3 Calibrated Generation Completed Successfully!")
