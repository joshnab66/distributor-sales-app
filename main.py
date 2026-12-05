import os
import json
import time
import requests
from datetime import date

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import func, case

from database import SessionLocal
from models import Sale, Retailer, Product

load_dotenv()

app = FastAPI()

# Models to try in order. If one is busy or unavailable, the next is used.
GEMINI_MODELS = [
    "gemini-flash-latest",
    "gemini-2.5-flash",
    "gemini-2.0-flash",
]


def month_range(month: str):
    year, mon = map(int, month.split("-"))
    start = date(year, mon, 1)
    end = date(year + (mon == 12), (mon % 12) + 1, 1)
    return start, end


@app.get("/")
def home():
    return {"message": "Hello, Joshna! The API is working."}


@app.get("/app")
def frontend():
    return FileResponse("index.html")


@app.get("/reports/monthly-summary")
def monthly_summary(month: str):
    start, end = month_range(month)
    db = SessionLocal()
    try:
        result = db.query(
            func.sum(case((Sale.record_type == "Sale", Sale.net_amount), else_=0)).label("total_sales"),
            func.sum(case((Sale.record_type == "Return", Sale.net_amount), else_=0)).label("total_returns"),
        ).filter(Sale.bill_date >= start, Sale.bill_date < end).one()

        total_sales = round(result.total_sales or 0, 2)
        total_returns = round(result.total_returns or 0, 2)

        return {
            "month": month,
            "total_sales": total_sales,
            "total_returns": total_returns,
            "net_revenue": round(total_sales + total_returns, 2),
        }
    finally:
        db.close()


@app.get("/reports/loss-by-route")
def loss_by_route(month: str):
    start, end = month_range(month)
    db = SessionLocal()
    try:
        rows = (
            db.query(
                Retailer.route_name,
                func.sum(case((Sale.record_type == "Sale", Sale.gross), else_=0)).label("gross"),
                func.sum(case((Sale.record_type == "Return", Sale.net_amount), else_=0)).label("returns"),
                func.sum(Sale.scheme_disc).label("scheme"),
                func.sum(Sale.free_value).label("free"),
            )
            .select_from(Retailer)
            .join(Sale, Sale.retailer_id == Retailer.id)
            .filter(Sale.bill_date >= start, Sale.bill_date < end)
            .group_by(Retailer.route_name)
            .all()
        )
        result = []
        for r in rows:
            gross = float(r.gross or 0)
            returns = abs(float(r.returns or 0))
            scheme = float(r.scheme or 0)
            free = float(r.free or 0)
            total = returns + scheme + free
            result.append({
                "route": r.route_name,
                "gross_sales": round(gross, 2),
                "returns": round(returns, 2),
                "scheme_discount": round(scheme, 2),
                "free_goods": round(free, 2),
                "total_loss": round(total, 2),
                "loss_pct": round(total / gross * 100, 2) if gross else 0,
            })
        return sorted(result, key=lambda x: x["total_loss"], reverse=True)
    finally:
        db.close()


@app.get("/reports/loss-by-product")
def loss_by_product(month: str):
    start, end = month_range(month)
    db = SessionLocal()
    try:
        rows = (
            db.query(
                Product.product_description,
                func.sum(case((Sale.record_type == "Return", Sale.net_amount), else_=0)).label("returns"),
                func.sum(Sale.scheme_disc).label("scheme"),
                func.sum(Sale.free_value).label("free"),
            )
            .select_from(Product)
            .join(Sale, Sale.product_code == Product.product_code)
            .filter(Sale.bill_date >= start, Sale.bill_date < end)
            .group_by(Product.product_description)
            .all()
        )
        result = []
        for r in rows:
            returns = abs(float(r.returns or 0))
            scheme = float(r.scheme or 0)
            free = float(r.free or 0)
            result.append({
                "product": r.product_description,
                "total_loss": round(returns + scheme + free, 2),
            })
        return sorted(result, key=lambda x: x["total_loss"], reverse=True)
    finally:
        db.close()


class ChatRequest(BaseModel):
    question: str
    month: str = "2026-05"


@app.post("/chat")
def chat(req: ChatRequest):
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return {"answer": "AI is not set up yet. Add GEMINI_API_KEY to the .env file and restart the server."}

    # Reuse the figures the app already calculates
    facts = {
        "summary": monthly_summary(month=req.month),
        "loss_by_route": loss_by_route(month=req.month),
        "top_loss_products": loss_by_product(month=req.month)[:10],
    }

    system_prompt = (
        "You are a business analyst assistant for an FMCG distributor. "
        "Answer ONLY using the figures in the data provided. "
        "Do not calculate new totals and do not invent numbers. "
        "If the data does not contain the answer, say so clearly. "
        "Use rupees (₹) and keep answers short and plain."
    )

    user_message = f"Data for {req.month}:\n{json.dumps(facts)}\n\nQuestion: {req.question}"

    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_message}]}],
        "generationConfig": {"temperature": 0.2},
    }

    # Try each model. If a model is busy (503 or 429), wait and retry it a few times.
    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for attempt in range(3):
            try:
                r = requests.post(url, params={"key": api_key}, json=payload, timeout=30)
            except requests.RequestException:
                time.sleep(2)
                continue

            if r.status_code == 200:
                try:
                    text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                    return {"answer": text}
                except (KeyError, IndexError, ValueError):
                    break  # unexpected reply format, try the next model

            if r.status_code in (429, 500, 503):
                time.sleep(2 * (attempt + 1))  # busy: wait and retry
                continue

            if r.status_code == 404:
                break  # model name not available, try the next model

            if r.status_code in (400, 401, 403):
                return {"answer": "The AI key was rejected. Check GEMINI_API_KEY in the .env file."}

            break

    return {"answer": "The AI service is busy right now. Wait a minute and ask the question again."}