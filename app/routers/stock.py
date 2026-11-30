"""Facility stock levels and the stock-depletion forecast (always scoped to the user)."""
from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException

import auth
from config import OPTIONS
from database import get_db
from dependencies import check_choice, current_user
from schemas import StockIn
from services.risk_model import risk_model
from services.stock import forecast_list, with_forecast

router = APIRouter()


@router.get("/api/stock")
def list_stock(user=Depends(current_user)):
    return forecast_list(user)


@router.post("/api/stock", status_code=201)
def save_stock(s: StockIn, user=Depends(current_user)):
    # As with shortage reports, the server sets the location from the account.
    if user["role"] == "district":
        s.country, s.district = user["country"], user["district"]
    elif user["role"] == "country":
        s.country = user["country"]
    s.facility, s.district = (s.facility or "").strip(), (s.district or "").strip()
    if not (2 <= len(s.facility) <= 100) or not (2 <= len(s.district) <= 100):
        raise HTTPException(status_code=422, detail="Facility and district must be 2 to 100 characters")
    check_choice(s.country, OPTIONS["countries"], "Country")
    check_choice(s.product_group, OPTIONS["product_groups"], "Product group")
    if not (0 <= s.stock_on_hand <= 10_000_000):
        raise HTTPException(status_code=422, detail="Stock on hand must be between 0 and 10,000,000")
    if not (0 < s.monthly_consumption <= 10_000_000):
        raise HTTPException(status_code=422, detail="Monthly use must be greater than 0")
    if s.next_delivery:
        try:
            when = date.fromisoformat(s.next_delivery)
        except ValueError:
            raise HTTPException(status_code=422, detail="Next delivery must be a date (YYYY-MM-DD)")
        if abs((when - date.today()).days) > 366:
            raise HTTPException(status_code=422, detail="Next delivery must be within a year of today")
    else:
        s.next_delivery = None
    if s.vendor:
        check_choice(s.vendor, OPTIONS["vendors"], "Supplier")
    else:
        s.vendor = None

    now = datetime.utcnow().isoformat(timespec="seconds")
    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM stock_levels WHERE LOWER(facility)=LOWER(?) AND LOWER(district)=LOWER(?) "
        "AND LOWER(country)=LOWER(?) AND product_group=?",
        (s.facility, s.district, s.country, s.product_group)).fetchone()
    values = (s.stock_on_hand, s.monthly_consumption, s.next_delivery, s.vendor, now)
    if existing:
        conn.execute("UPDATE stock_levels SET stock_on_hand=?, monthly_consumption=?, next_delivery=?, vendor=?, "
                     "updated_at=?, is_demo=0 WHERE id=?", values + (existing["id"],))
        item_id = existing["id"]
    else:
        cur = conn.execute(
            "INSERT INTO stock_levels (facility, district, country, product_group, stock_on_hand, monthly_consumption, "
            "next_delivery, vendor, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (s.facility, s.district, s.country, s.product_group) + values)
        item_id = cur.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM stock_levels WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return with_forecast(row, risk_model)


@router.delete("/api/stock/{item_id}")
def delete_stock(item_id: int, user=Depends(current_user)):
    conn = get_db()
    row = conn.execute("SELECT * FROM stock_levels WHERE id = ?", (item_id,)).fetchone()
    if row is None or not auth.in_scope(user, row["country"], row["district"]):
        conn.close()
        raise HTTPException(status_code=404, detail="Stock record not found")
    conn.execute("DELETE FROM stock_levels WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return {"deleted": item_id}
