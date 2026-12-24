"""Zero-Waste Resource Optimizer & Cross-Validated ML Engine for Harvest Zero."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

PROJECT_DIR = Path(__file__).resolve().parent
DATA_CSV = PROJECT_DIR / "food_wastage.csv"

DAY_MAP = {
    "Friday": 0,
    "Monday": 1,
    "Saturday": 2,
    "Sunday": 3,
    "Thursday": 4,
    "Tuesday": 5,
    "Wednesday": 6,
}
WEATHER_MAP = {"Cloudy": 0, "Rainy": 1, "Sunny": 2}
MEAL_MAP = {"Breakfast": 0, "Dinner": 1, "Lunch": 2}

MENU_DATA = {
    "Monday": {
        "Breakfast": "Pongal + Idly + Medu Vada + Sambar",
        "Lunch": "Chicken-65 + Rice + Rasam + Kootu",
        "Dinner": "Chapathi + Paneer Masala + Variety Rice",
    },
    "Tuesday": {
        "Breakfast": "Dosa + Semiya + Chutney",
        "Lunch": "Fish Fry + Rice + Rasam + Veg Curry",
        "Dinner": "Idiyappam + Chicken Gravy + Veg Gravy",
    },
    "Wednesday": {
        "Breakfast": "Poori + Channa Masala + Upma",
        "Lunch": "Mutton Chettinad + Ghee Rice + Rasam",
        "Dinner": "White Sauce Pasta + Chapathi + Dal",
    },
    "Thursday": {
        "Breakfast": "Dosa + Rava Kitchadi + Tomato Thokku",
        "Lunch": "Pepper Chicken + Dalcha + Rasam",
        "Dinner": "Dosa + Mixed Veg Gravy + Mint Rice",
    },
    "Friday": {
        "Breakfast": "Idly + Kadalai Kari + Semiya",
        "Lunch": "Egg Roast + Rice + Moor Kulambu",
        "Dinner": "Veg Biryani + Chapathi + Raitha",
    },
    "Saturday": {
        "Breakfast": "Sweet Pongal + Dosa + Medu Vada",
        "Lunch": "Chilly Chicken + Veg Dalcha + Rasam",
        "Dinner": "Parotta + Chicken Gravy + Variety Rice",
    },
    "Sunday": {
        "Breakfast": "French Toast + Omelette + Idly",
        "Lunch": "Mushroom Gravy + Rice + Payasam",
        "Dinner": "Dosa + Sambar + Chutney",
    },
}

FEATURES = ["Day_enc", "Weather_enc", "Meal_enc", "Attendance", "Cooked_Qty(kg)"]


class HarvestEngine:
    """In-memory trained CV ensemble and optimizer initialized from food_wastage.csv."""

    def __init__(self) -> None:
        self.df = pd.read_csv(DATA_CSV)
        self.df["Day_enc"] = self.df["Day"].map(DAY_MAP)
        self.df["Weather_enc"] = self.df["Weather"].map(WEATHER_MAP)
        self.df["Meal_enc"] = self.df["Meal_Type"].map(MEAL_MAP)

        X = self.df[FEATURES]
        y = self.df["Wasted_Qty(kg)"].astype(float)

        cv = KFold(n_splits=5, shuffle=True, random_state=42)
        candidates = {
            "Random Forest": RandomForestRegressor(n_estimators=200, max_depth=12, random_state=42),
            "HistGradientBoosting": HistGradientBoostingRegressor(max_depth=5, learning_rate=0.06, random_state=42),
            "Ridge Regression": make_pipeline(StandardScaler(), Ridge(alpha=1.0)),
        }

        self.leaderboard: list[dict[str, Any]] = []
        best_name = "Random Forest"
        best_mae = float("inf")

        for name, est in candidates.items():
            oof = np.clip(cross_val_predict(est, X, y, cv=cv), 0.0, None)
            mae = float(mean_absolute_error(y, oof))
            rmse = float(np.sqrt(mean_squared_error(y, oof)))
            r2 = float(r2_score(y, oof))
            self.leaderboard.append({
                "model": name,
                "mae": round(mae, 3),
                "rmse": round(rmse, 3),
                "r2": round(r2, 4),
                "is_best": False,
            })
            if mae < best_mae:
                best_mae = mae
                best_name = name

        self.leaderboard.sort(key=lambda r: r["mae"])
        for row in self.leaderboard:
            row["is_best"] = row["model"] == best_name

        self.best_model_name = best_name
        self.best_model = candidates[best_name]
        self.best_model.fit(X, y)

        perm = permutation_importance(self.best_model, X, y, n_repeats=8, random_state=42)
        raw_imp = np.maximum(0.0, perm.importances_mean)
        total = float(raw_imp.sum()) or 1.0
        labels = ["Day of Week", "Weather", "Meal Service", "Expected Attendance", "Planned Prep (kg)"]
        self.drivers = sorted(
            [{"feature": lbl, "importance": round(float(v / total), 4)} for lbl, v in zip(labels, raw_imp)],
            key=lambda d: d["importance"],
            reverse=True,
        )

    def _predict_single(self, day: str, weather: str, meal_type: str, attendance: int, cooked_qty: float) -> float:
        row = pd.DataFrame([{
            "Day_enc": DAY_MAP[day],
            "Weather_enc": WEATHER_MAP[weather],
            "Meal_enc": MEAL_MAP[meal_type],
            "Attendance": int(attendance),
            "Cooked_Qty(kg)": float(cooked_qty),
        }])
        return max(0.0, float(self.best_model.predict(row)[0]))

    def optimize_shift(
        self,
        day: str,
        weather: str,
        meal_type: str,
        attendance: int,
        planned_qty: float,
    ) -> dict[str, Any]:
        if day not in DAY_MAP or weather not in WEATHER_MAP or meal_type not in MEAL_MAP:
            raise ValueError("Invalid day, weather, or meal_type selection.")

        pred_waste = self._predict_single(day, weather, meal_type, attendance, planned_qty)
        co2_kg = pred_waste * 2.5
        cost_inr = pred_waste * 100.0
        meals_lost = int(round(pred_waste / 0.35))
        waste_pct = (pred_waste / planned_qty * 100.0) if planned_qty > 0 else 0.0

        risk = "LOW"
        if waste_pct >= 8.0 or pred_waste >= 7.0:
            risk = "HIGH"
        elif waste_pct >= 4.5 or pred_waste >= 4.0:
            risk = "MODERATE"

        # Demand baseline (~0.19 kg consumed per student) to balance waste vs shortage risk
        demand_baseline = round(attendance * 0.192, 1)
        min_safe_qty = max(45.0, round(demand_baseline * 0.96, 1))
        max_sweep = min(150.0, max(planned_qty + 15.0, demand_baseline + 25.0))
        sweep_qtys = np.linspace(max(45.0, demand_baseline - 20.0), max_sweep, 19)

        best_score = float("inf")
        optimal_qty = planned_qty
        optimal_waste = pred_waste
        curve = []

        for q in sweep_qtys:
            q_val = round(float(q), 1)
            w_val = self._predict_single(day, weather, meal_type, attendance, q_val)
            shortage_kg = max(0.0, demand_baseline - (q_val - w_val))
            # Composite penalty: heavily penalize student under-serving + excess food waste
            penalty = w_val + 2.8 * shortage_kg
            if penalty < best_score:
                best_score = penalty
                optimal_qty = q_val
                optimal_waste = w_val
            curve.append({
                "prep_kg": q_val,
                "waste_kg": round(w_val, 2),
                "shortage_risk_kg": round(shortage_kg, 2),
            })

        waste_saved = max(0.0, round(pred_waste - optimal_waste, 2))
        co2_saved = round(waste_saved * 2.5, 2)
        cost_saved = round(waste_saved * 100.0, 0)

        directives = []
        if planned_qty > optimal_qty + 1.5:
            directives.append(
                f"Trim initial batch prep by {planned_qty - optimal_qty:.1f} kg (target {optimal_qty:.1f} kg) and hold 15% as staggered reserve."
            )
        elif planned_qty < min_safe_qty:
            directives.append(
                f"Increase base prep toward {optimal_qty:.1f} kg to prevent mid-service shortages for {attendance} diners."
            )
        else:
            directives.append(f"Planned batch of {planned_qty:.1f} kg sits closely aligned with optimal zero-waste equilibrium ({optimal_qty:.1f} kg).")

        if weather == "Rainy":
            directives.append("Rainy weather elasticity drops campus footfall; prioritize modular batch steaming over bulk trays.")
        elif weather == "Sunny":
            directives.append("High sunny-day turnout expected; deploy staggered second-half refill batching around T+45 mins.")
        else:
            directives.append("Cloudy baseline turnout; maintain standard portion scoops and monitor counter depletion at T+30 mins.")

        menu_str = MENU_DATA[day][meal_type]
        menu_items = [item.strip() for item in menu_str.split("+")]

        best_row = next((r for r in self.leaderboard if r["is_best"]), self.leaderboard[0])

        return {
            "inputs": {
                "day": day,
                "weather": weather,
                "meal_type": meal_type,
                "attendance": attendance,
                "planned_qty": round(planned_qty, 1),
            },
            "menu_raw": menu_str,
            "menu_items": menu_items,
            "prediction": {
                "waste_kg": round(pred_waste, 2),
                "waste_pct": round(waste_pct, 2),
                "co2_kg": round(co2_kg, 2),
                "cost_inr": round(cost_inr, 0),
                "meals_lost": meals_lost,
                "risk": risk,
                "model_name": self.best_model_name,
                "cv_r2": best_row["r2"],
                "cv_mae": best_row["mae"],
            },
            "optimization": {
                "optimal_prep_kg": round(optimal_qty, 1),
                "optimal_waste_kg": round(optimal_waste, 2),
                "demand_baseline_kg": demand_baseline,
                "waste_saved_kg": waste_saved,
                "co2_saved_kg": co2_saved,
                "cost_saved_inr": cost_saved,
                "curve": curve,
            },
            "directives": directives,
        }

    def analytics_summary(self) -> dict[str, Any]:
        day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        by_day = (
            self.df.groupby("Day")["Wasted_Qty(kg)"].mean().reindex(day_order).round(2).to_dict()
        )
        by_weather = self.df.groupby("Weather")["Wasted_Qty(kg)"].mean().round(2).to_dict()
        by_meal = self.df.groupby("Meal_Type")["Wasted_Qty(kg)"].mean().round(2).to_dict()
        return {
            "total_records": len(self.df),
            "avg_waste_kg": round(float(self.df["Wasted_Qty(kg)"].mean()), 2),
            "avg_cooked_kg": round(float(self.df["Cooked_Qty(kg)"].mean()), 2),
            "best_model": self.best_model_name,
            "leaderboard": self.leaderboard,
            "drivers": self.drivers,
            "by_day": [{"label": k[:3], "full": k, "waste_kg": v} for k, v in by_day.items()],
            "by_weather": [{"label": k, "waste_kg": v} for k, v in by_weather.items()],
            "by_meal": [{"label": k, "waste_kg": v} for k, v in by_meal.items()],
        }
