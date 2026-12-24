"""FastAPI backend for HARVEST ZERO — Botanical Culinary Wastage & Resource Optimizer."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from optimizer_core import DAY_MAP, MEAL_MAP, WEATHER_MAP, HarvestEngine

PROJECT_DIR = Path(__file__).resolve().parent
STATIC_DIR = PROJECT_DIR / "static"


class OptimizeRequest(BaseModel):
    day: str = "Monday"
    weather: str = "Sunny"
    meal_type: str = "Lunch"
    attendance: int = Field(default=460, ge=250, le=700)
    planned_qty: float = Field(default=95.0, ge=40.0, le=180.0)


def create_app() -> FastAPI:
    app = FastAPI(title="Harvest Zero — Culinary Wastage & Resource Optimizer", version="3.0.0")
    engine = HarvestEngine()

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/")
    def index() -> FileResponse:
        idx = STATIC_DIR / "index.html"
        if not idx.exists():
            raise HTTPException(status_code=404, detail="Frontend assets not found")
        return FileResponse(str(idx))

    @app.get("/api/health")
    def health() -> dict[str, Any]:
        return {
            "status": "online",
            "records": len(engine.df),
            "best_model": engine.best_model_name,
            "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"],
            "meals": list(MEAL_MAP.keys()),
            "weathers": list(WEATHER_MAP.keys()),
        }

    @app.post("/api/optimize")
    def optimize(req: OptimizeRequest) -> dict[str, Any]:
        try:
            return engine.optimize_shift(
                day=req.day,
                weather=req.weather,
                meal_type=req.meal_type,
                attendance=req.attendance,
                planned_qty=req.planned_qty,
            )
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/benchmark")
    def benchmark() -> dict[str, Any]:
        return engine.analytics_summary()

    @app.get("/api/ledger")
    def ledger(
        day: str = Query(default="All"),
        meal_type: str = Query(default="All"),
        weather: str = Query(default="All"),
        limit: int = Query(default=60, ge=10, le=540),
    ) -> dict[str, Any]:
        sub = engine.df
        if day != "All":
            sub = sub[sub["Day"] == day]
        if meal_type != "All":
            sub = sub[sub["Meal_Type"] == meal_type]
        if weather != "All":
            sub = sub[sub["Weather"] == weather]

        rows = [
            {
                "date": str(r["Date"]),
                "day": str(r["Day"]),
                "meal_type": str(r["Meal_Type"]),
                "menu": str(r["Menu"]),
                "weather": str(r["Weather"]),
                "attendance": int(r["Attendance"]),
                "cooked_kg": round(float(r["Cooked_Qty(kg)"]), 2),
                "wasted_kg": round(float(r["Wasted_Qty(kg)"]), 2),
                "co2_kg": round(float(r["Wasted_Qty(kg)"]) * 2.5, 2),
            }
            for _, r in sub.tail(limit).iloc[::-1].iterrows()
        ]
        return {"total_matching": len(sub), "rows": rows}

    @app.get("/api/export")
    def export_report(fmt: str = Query(default="md")) -> PlainTextResponse:
        if fmt == "csv":
            return PlainTextResponse(
                content=engine.df.drop(columns=["Day_enc", "Weather_enc", "Meal_enc"]).to_csv(index=False),
                media_type="text/csv; charset=utf-8",
                headers={"Content-Disposition": 'attachment; filename="harvest_zero_ledger.csv"'},
            )

        summary = engine.analytics_summary()
        lines = [
            "# Harvest Zero — Sustainable Canteen Wastage Audit Report",
            "",
            f"- **Dataset Size:** {summary['total_records']} service shifts",
            f"- **Historical Average Waste:** {summary['avg_waste_kg']} kg / shift (Avg Prep: {summary['avg_cooked_kg']} kg)",
            f"- **Selected Champion Model:** {summary['best_model']} (5-Fold KFold CV)",
            "",
            "## 5-Fold Cross-Validation Leaderboard",
            "| Model | MAE (kg) | RMSE (kg) | R² |",
            "| --- | ---: | ---: | ---: |",
        ]
        for row in summary["leaderboard"]:
            lines.append(f"| {row['model']} | {row['mae']} | {row['rmse']} | {row['r2']} |")

        lines.extend(["", "## Average Wastage by Weather"])
        for w in summary["by_weather"]:
            lines.append(f"- **{w['label']}:** {w['waste_kg']} kg")

        return PlainTextResponse(
            content="\n".join(lines),
            media_type="text/markdown; charset=utf-8",
            headers={"Content-Disposition": 'attachment; filename="harvest_zero_audit_report.md"'},
        )

    return app


app = create_app()
