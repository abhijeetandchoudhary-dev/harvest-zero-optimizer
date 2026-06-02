# ============================================================
# 🥘 FOOD WASTAGE PREDICTION IN COLLEGE CANTEENS
# Author : Sabilah Sathak
# ============================================================

# --- IMPORT LIBRARIES ---
import pandas as pd
import random
import numpy as np
from datetime import datetime, timedelta
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score, mean_absolute_error
random.seed(42)
np.random.seed(42)
import matplotlib.pyplot as plt
import joblib
import seaborn as sns

# ============================================================
# STEP 1: DATA GENERATION (synthetic dataset for 500 students)
# ============================================================

menu = {
    "Monday": {
        "Breakfast": "Pongal + Idly + Medu Vada + Sambar",
        "Lunch": "Chicken-65 + Rice + Rasam + Kootu",
        "Dinner": "Chapathi + Paneer Masala + Variety Rice"
    },
    "Tuesday": {
        "Breakfast": "Dosa + Semiya + Chutney",
        "Lunch": "Fish Fry + Rice + Rasam + Veg Curry",
        "Dinner": "Idiyappam + Chicken Gravy + Veg Gravy"
    },
    "Wednesday": {
        "Breakfast": "Poori + Channa Masala + Upma",
        "Lunch": "Mutton Chettinad + Ghee Rice + Rasam",
        "Dinner": "White Sauce Pasta + Chapathi + Dal"
    },
    "Thursday": {
        "Breakfast": "Dosa + Rava Kitchadi + Tomato Thokku",
        "Lunch": "Pepper Chicken + Dalcha + Rasam",
        "Dinner": "Dosa + Mixed Veg Gravy + Mint Rice"
    },
    "Friday": {
        "Breakfast": "Idly + Kadalai Kari + Semiya",
        "Lunch": "Egg Roast + Rice + Moor Kulambu",
        "Dinner": "Veg Biryani + Chapathi + Raitha"
    },
    "Saturday": {
        "Breakfast": "Sweet Pongal + Dosa + Medu Vada",
        "Lunch": "Chilly Chicken + Veg Dalcha + Rasam",
        "Dinner": "Parotta + Chicken Gravy + Variety Rice"
    },
    "Sunday": {
        "Breakfast": "French Toast + Omelette + Idly",
        "Lunch": "Mushroom Gravy + Rice + Payasam",
        "Dinner": "Dosa + Sambar + Chutney"
    }
}

weather_options = ["Sunny", "Cloudy", "Rainy"]

def get_attendance(weather):
    if weather == "Sunny":
        return random.randint(450, 500)
    elif weather == "Cloudy":
        return random.randint(420, 460)
    else:
        return random.randint(350, 420)

def get_quantities(attendance, weather):
    # Cooked quantity linked strongly to attendance
    cooked_qty = attendance / 5 + random.uniform(-1, 1)

    # Adjust wastage by weather
    if weather == "Rainy":
        waste_percent = random.uniform(0.01, 0.03)   # less crowd = less waste
    elif weather == "Cloudy":
        waste_percent = random.uniform(0.03, 0.05)
    else:
        waste_percent = random.uniform(0.05, 0.08)   # sunny = full crowd, more waste

    wasted_qty = cooked_qty * waste_percent
    return round(cooked_qty, 2), round(wasted_qty, 2)


start_date = datetime(2025, 10, 1)
records = []

for i in range(180):  # 180 days × 3 meals (≈ 6 months of data)
    date = start_date + timedelta(days=i)
    day = date.strftime("%A")
    if day not in menu:
        continue
    weather = random.choice(weather_options)
    for meal_type, meal_name in menu[day].items():
        attendance = get_attendance(weather)
        cooked_qty, wasted_qty = get_quantities(attendance, weather)
        records.append({
            "Date": date.strftime("%Y-%m-%d"),
            "Day": day,
            "Meal_Type": meal_type,
            "Menu": meal_name,
            "Weather": weather,
            "Attendance": attendance,
            "Cooked_Qty(kg)": cooked_qty,
            "Wasted_Qty(kg)": wasted_qty
        })

data = pd.DataFrame(records)
data.to_csv("food_wastage.csv", index=False)
print("✅ Dataset generated successfully with shape:", data.shape)

# ============================================================
# STEP 2: MODEL TRAINING & PREDICTION
# ============================================================

day_encoder = LabelEncoder()
weather_encoder = LabelEncoder()
meal_encoder = LabelEncoder()

data['Day_enc'] = day_encoder.fit_transform(data['Day'])
data['Weather_enc'] = weather_encoder.fit_transform(data['Weather'])
data['Meal_enc'] = meal_encoder.fit_transform(data['Meal_Type'])

X = data[['Day_enc', 'Weather_enc', 'Meal_enc', 'Attendance', 'Cooked_Qty(kg)']]
y = data['Wasted_Qty(kg)']

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
model = RandomForestRegressor(
    n_estimators=800,
    max_depth=12,
    min_samples_split=2,
    random_state=42
)


model.fit(X_train, y_train)

y_pred = model.predict(X_test)

r2 = r2_score(y_test, y_pred)
mae = mean_absolute_error(y_test, y_pred)
print(f"\n✅ Model Trained Successfully!")
print(f"R² Score: {r2:.2f}")
print(f"Mean Absolute Error: {mae:.2f} kg")

accuracy = max(0, r2) * 100  # Convert R² into percentage (no negatives)
print(f"Model Accuracy: {accuracy:.2f}%")


plt.figure(figsize=(6,5))
plt.scatter(y_test, y_pred, color='darkorange')
plt.xlabel("Actual Wastage (kg)")
plt.ylabel("Predicted Wastage (kg)")
plt.title("Actual vs Predicted Food Wastage")
plt.grid(True)
plt.show()

sample = pd.DataFrame({
    'Day_enc': [day_encoder.transform(['Monday'])[0]],
    'Weather_enc': [weather_encoder.transform(['Sunny'])[0]],
    'Meal_enc': [meal_encoder.transform(['Lunch'])[0]],
    'Attendance': [480],
    'Cooked_Qty(kg)': [95]
})
predicted = model.predict(sample)
print(f"Predicted Wastage for 480 students (Lunch on Sunny Monday): {predicted[0]:.2f} kg")

joblib.dump(model, 'food_wastage_model.pkl')
print("Model saved successfully!")

# ============================================================
# STEP 3: VISUALIZATIONS FOR REPORT/PRESENTATION
# ============================================================

# 1️⃣ Attendance vs. Wastage
plt.figure(figsize=(7,5))
plt.scatter(data['Attendance'], data['Wasted_Qty(kg)'], color='green', alpha=0.7)
plt.title("Attendance vs Food Wastage")
plt.xlabel("Number of Students")
plt.ylabel("Wasted Food (kg)")
plt.grid(True)
plt.show()

# 2️⃣ Average Wastage per Day
avg_waste = data.groupby('Day')['Wasted_Qty(kg)'].mean().sort_values()
plt.figure(figsize=(8,5))
avg_waste.plot(kind='bar', color='coral')
plt.title("Average Food Wastage by Day")
plt.xlabel("Day of the Week")
plt.ylabel("Average Wastage (kg)")
plt.xticks(rotation=45)
plt.grid(axis='y')
plt.show()

# 3️⃣ Weather Impact on Wastage
plt.figure(figsize=(7,5))
data.boxplot(column='Wasted_Qty(kg)', by='Weather', grid=False, patch_artist=True,
             boxprops=dict(facecolor='lightblue', color='blue'),
             medianprops=dict(color='red', linewidth=2))
plt.title("Weather Impact on Food Wastage")
plt.suptitle("")
plt.xlabel("Weather Condition")
plt.ylabel("Wasted Quantity (kg)")
plt.show()

# 4️⃣ Correlation Pairplot (Bonus)
sns.pairplot(data[['Attendance', 'Cooked_Qty(kg)', 'Wasted_Qty(kg)']], diag_kind='kde')
plt.suptitle("Correlation Between Key Mess Metrics", y=1.02)
plt.show()
