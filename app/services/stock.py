"""Facility stock-depletion forecast.

A facility reports how much stock it has and how much it uses in a month. From that the
service estimates the date the stock runs out, and compares it with the scheduled arrival
of the next shipment adjusted for that shipment's predicted delay risk:

    days of stock      = stock on hand / (monthly use / 30.4)
    run-out date       = today + days of stock
    expected arrival   = scheduled arrival + P(late) x average delay of late shipments
    late-case arrival  = scheduled arrival + 75th-percentile delay of late shipments

The delay figures come from the SCMS history (app/data/delay_stats.json, made by
scripts/make_delay_stats.py). The forecast is a planning estimate, not a guarantee: it
assumes steady consumption and uses historical delays.
"""
from datetime import date, timedelta

import auth
from config import DELAY_STATS, STATS
from database import get_db

DAYS_PER_MONTH = 30.4
# With no delivery scheduled: a stock-out is expected if stock lasts less than a typical
# order-to-delivery time, and the facility is at risk if it lasts less than two months.
NO_DELIVERY_STOCKOUT_DAYS = 30
NO_DELIVERY_WARNING_DAYS = 60

STATUS_ORDER = {"stockout_expected": 0, "at_risk": 1, "ok": 2}


def delay_figures(country):
    """Average and 75th-percentile delay (days) of late shipments for a country, or overall."""
    figures = DELAY_STATS["countries"].get(country, DELAY_STATS["overall"])
    return figures["mean_delay_days"], figures["p75_delay_days"]


def forecast_stock(stock_on_hand, monthly_consumption, next_delivery, p_late, mean_delay, p75_delay, today):
    """Pure function: forecast when stock runs out and whether the next delivery arrives in time.

    next_delivery is a date or None; p_late is the probability (0 to 1) that the delivery is late.
    """
    out = {"days_of_stock": None, "stockout_date": None, "expected_arrival": None,
           "late_case_arrival": None, "gap_days": 0, "status": "ok", "message": ""}
    daily = monthly_consumption / DAYS_PER_MONTH if monthly_consumption > 0 else 0
    if daily <= 0:
        out["message"] = "No consumption recorded, so no run-out date can be estimated."
        return out
    days = stock_on_hand / daily
    stockout = today + timedelta(days=days)
    out["days_of_stock"] = round(days, 1)
    out["stockout_date"] = stockout.isoformat()

    if next_delivery is None:
        if days < NO_DELIVERY_STOCKOUT_DAYS:
            out["status"] = "stockout_expected"
            out["message"] = (f"Stock lasts about {days:.0f} days and no delivery is scheduled. "
                              "Order or request a transfer now.")
        elif days < NO_DELIVERY_WARNING_DAYS:
            out["status"] = "at_risk"
            out["message"] = f"Stock lasts about {days:.0f} days and no delivery is scheduled. Plan an order now."
        else:
            out["message"] = f"Stock lasts about {days:.0f} days. No delivery is scheduled yet."
        return out

    expected = next_delivery + timedelta(days=p_late * mean_delay)
    late_case = next_delivery + timedelta(days=p75_delay)
    out["expected_arrival"] = expected.isoformat()
    out["late_case_arrival"] = late_case.isoformat()
    out["gap_days"] = max(0, (expected - stockout).days)

    if stockout < expected:
        out["status"] = "stockout_expected"
        out["message"] = (f"Stock is expected to run out about {out['gap_days']} days before the next delivery "
                          f"arrives. Request an emergency transfer or expedite the shipment.")
    elif stockout < late_case:
        out["status"] = "at_risk"
        out["message"] = ("Stock should last until the delivery if it is on time, but a typical late delivery "
                          "would leave the facility without stock. Confirm the delivery date with the supplier.")
    else:
        out["message"] = "Stock should last until the next delivery, even if it is late."
    return out


def delivery_risk(country, vendor, risk_model):
    """Probability that the facility's next delivery is late, and where the estimate came from."""
    if vendor and risk_model.loaded:
        from schemas import ShipmentIn
        shipment = ShipmentIn(vendor=vendor, country=country, shipment_mode="Unknown", inco_term="N/A - From RDC",
                              fulfill_via="From RDC", product_group="ARV")
        raw = float(risk_model.predict_proba(risk_model.build_row(shipment))[:, 1][0])
        return risk_model.calibrate(raw), "model prediction for this supplier and country"
    snapshot = risk_model.snapshot or {}
    country_hist = snapshot.get("countries", {}).get(country)
    if country_hist:
        return float(country_hist["recent_late_rate"]), "recent late rate of shipments to this country"
    return float(STATS["overall_late_rate"]), "overall historical late rate"


def with_forecast(row, risk_model, today=None):
    """A stock_levels row plus its forecast."""
    today = today or date.today()
    item = dict(row)
    p_late, basis = delivery_risk(item["country"], item.get("vendor"), risk_model)
    mean_delay, p75_delay = delay_figures(item["country"])
    next_delivery = date.fromisoformat(item["next_delivery"]) if item.get("next_delivery") else None
    item.update(forecast_stock(item["stock_on_hand"], item["monthly_consumption"], next_delivery,
                               p_late, mean_delay, p75_delay, today))
    item["delivery_late_probability"] = round(p_late, 4)
    item["risk_basis"] = basis
    return item


def forecast_list(user, risk_model=None):
    """All stock records the user may see, with forecasts, most urgent first."""
    if risk_model is None:
        from services.risk_model import risk_model
    where, params = auth.scope_sql(user)
    conn = get_db()
    rows = [dict(r) for r in conn.execute("SELECT * FROM stock_levels WHERE " + where, params).fetchall()]
    conn.close()
    items = [with_forecast(r, risk_model) for r in rows]
    items.sort(key=lambda x: (STATUS_ORDER[x["status"]], x["days_of_stock"] if x["days_of_stock"] is not None else 1e9))
    return items
