"""
Credits router — Carbon credit market with MongoDB persistence.

GET  /api/credits/price
GET  /api/credits/price/history
POST /api/credits/trade
GET  /api/credits/portfolio/{user_id}
GET  /api/credits/trades
"""
from __future__ import annotations
import logging, os, traceback, uuid
from datetime import datetime, timedelta, timezone
from typing import List, Literal, Optional

from fastapi import APIRouter, HTTPException, Query, status
from pydantic import BaseModel, Field, validator
from pymongo import DESCENDING

from fastapi import Depends
from routers.auth import get_current_user, ensure_owner
from database import Collections, get_db

logger   = logging.getLogger(__name__)
router   = APIRouter()

BASE_PRICE       = float(os.getenv("CARBON_CREDIT_BASE_PRICE", "12.34"))
MAX_TRADE_AMOUNT = int(os.getenv("MAX_TRADE_AMOUNT", "10000"))


# ── Price helpers ─────────────────────────────────────────────────────────────

async def _current_price() -> float:
    """Simulate live price from buy/sell pressure in last 24 h."""
    try:
        db     = await get_db()
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
        trades = await db[Collections.TRADES].find(
            {"timestamp": {"$gte": cutoff}},
            {"action": 1, "amount": 1, "_id": 0},
        ).to_list(length=5000)

        buy_vol  = sum(t["amount"] for t in trades if t.get("action") == "buy")
        sell_vol = sum(t["amount"] for t in trades if t.get("action") == "sell")
        total    = buy_vol + sell_vol

        if total > 0:
            pressure = (buy_vol - sell_vol) / total   # -1 … +1
            price    = BASE_PRICE + BASE_PRICE * 0.08 * pressure
        else:
            price = BASE_PRICE

        return round(max(price, 0.01), 4)
    except Exception:
        return round(BASE_PRICE, 4)


async def _price_history(hours: int = 24) -> list:
    """Build hourly OHLC buckets from stored trades."""
    try:
        db     = await get_db()
        now    = datetime.now(timezone.utc)
        cutoff = (now - timedelta(hours=hours)).isoformat()
        trades = await db[Collections.TRADES].find(
            {"timestamp": {"$gte": cutoff}},
            {"action": 1, "amount": 1, "price": 1, "timestamp": 1, "_id": 0},
        ).sort("timestamp", 1).to_list(length=50000)

        history    = []
        last_close = BASE_PRICE

        for h in range(hours, 0, -1):
            b_end   = now - timedelta(hours=h - 1)
            b_start = now - timedelta(hours=h)
            bucket  = [t for t in trades
                       if b_start.isoformat() <= t.get("timestamp", "") < b_end.isoformat()]
            if bucket:
                prices     = [t.get("price", BASE_PRICE) for t in bucket]
                last_close = prices[-1]
                history.append({
                    "timestamp": b_start.isoformat(),
                    "open":  round(prices[0],       4),
                    "high":  round(max(prices),      4),
                    "low":   round(min(prices),      4),
                    "close": round(last_close,       4),
                    "volume": round(sum(t.get("amount", 0) for t in bucket), 4),
                })
            else:
                history.append({
                    "timestamp": b_start.isoformat(),
                    "open": round(last_close, 4), "high": round(last_close, 4),
                    "low":  round(last_close, 4), "close": round(last_close, 4),
                    "volume": 0,
                })
        return history
    except Exception as exc:
        logger.error(f"price_history error: {exc}")
        return []


# ── Models ────────────────────────────────────────────────────────────────────

class TradeRequest(BaseModel):
    user_id: str             = Field(..., min_length=1)
    action:  Literal["buy", "sell"]
    amount:  float           = Field(..., gt=0)

    @validator("user_id")
    def strip_uid(cls, v): return v.strip()

    @validator("amount")
    def cap_amount(cls, v):
        max_a = int(os.getenv("MAX_TRADE_AMOUNT", "10000"))
        if v > max_a:
            raise ValueError(f"amount cannot exceed {max_a}")
        return round(v, 6)


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/price")
async def get_price():
    try:
        price  = await _current_price()
        db     = await get_db()
        cutoff = (datetime.now(timezone.utc) - timedelta(hours=24)).isoformat()
        trades = await db[Collections.TRADES].find(
            {"timestamp": {"$gte": cutoff}},
            {"action": 1, "amount": 1, "price": 1, "_id": 0},
        ).to_list(length=5000)

        buy_vol    = round(sum(t["amount"] for t in trades if t.get("action") == "buy"),  4)
        sell_vol   = round(sum(t["amount"] for t in trades if t.get("action") == "sell"), 4)
        prices_24h = [t.get("price", BASE_PRICE) for t in trades]
        open_price = prices_24h[0] if prices_24h else price
        change     = round(price - open_price, 4)
        change_pct = round((change / open_price) * 100, 2) if open_price else 0.0

        return {
            "success":     True,
            "symbol":      "CO2C",
            "name":        "Carbon Credit",
            "price":       price,
            "currency":    "USD",
            "change_24h":  change,
            "change_pct":  change_pct,
            "volume_24h":  round(buy_vol + sell_vol, 4),
            "buy_volume":  buy_vol,
            "sell_volume": sell_vol,
            "trades_24h":  len(trades),
            "timestamp":   datetime.now(timezone.utc).isoformat(),
        }
    except Exception as exc:
        logger.error(f"get_price error: {exc}\n{traceback.format_exc()}")
        raise HTTPException(500, {"success": False, "message": "Failed to fetch price.", "code": "PRICE_ERROR"})


@router.get("/price/history")
async def get_price_history(hours: int = Query(default=24, ge=1, le=168)):
    try:
        return {"success": True, "symbol": "CO2C", "hours": hours, "history": await _price_history(hours)}
    except Exception as exc:
        logger.error(f"price_history error: {exc}\n{traceback.format_exc()}")
        raise HTTPException(500, {"success": False, "message": "Failed to fetch history.", "code": "HISTORY_ERROR"})


@router.post("/trade", status_code=201)
async def trade(req: TradeRequest, current_user: dict = Depends(get_current_user)):
    ensure_owner(current_user, req.user_id)
    try:
        price = await _current_price()
        db    = await get_db()
        pcol  = db[Collections.PORTFOLIO]
        tcol  = db[Collections.TRADES]

        # Get or create portfolio
        portfolio = await pcol.find_one({"user_id": req.user_id})
        if not portfolio:
            portfolio = {
                "user_id":      req.user_id,
                "holdings":     0.0,
                "total_bought": 0.0,
                "total_sold":   0.0,
                "total_spent":  0.0,
                "total_earned": 0.0,
                "created_at":   datetime.now(timezone.utc).isoformat(),
                "updated_at":   datetime.now(timezone.utc).isoformat(),
            }
            await pcol.insert_one(portfolio)

        # Sell guard
        if req.action == "sell":
            holdings = float(portfolio.get("holdings", 0))
            if req.amount > holdings:
                raise HTTPException(400, {
                    "success":  False,
                    "message":  f"Insufficient holdings. Have {holdings}, tried to sell {req.amount}.",
                    "code":     "INSUFFICIENT_HOLDINGS",
                    "holdings": holdings,
                })

        total_value  = round(req.amount * price, 4)
        trade_id     = str(uuid.uuid4())
        now          = datetime.now(timezone.utc).isoformat()

        trade_doc = {
            "id":          trade_id,
            "user_id":     req.user_id,
            "action":      req.action,
            "amount":      req.amount,
            "price":       price,
            "total_value": total_value,
            "status":      "filled",
            "timestamp":   now,
        }
        await tcol.insert_one(trade_doc)

        # Update portfolio with $inc for atomicity
        if req.action == "buy":
            await pcol.update_one(
                {"user_id": req.user_id},
                {"$inc": {"holdings": req.amount, "total_bought": req.amount, "total_spent": total_value},
                 "$set": {"updated_at": now}},
                upsert=True,
            )
        else:
            await pcol.update_one(
                {"user_id": req.user_id},
                {"$inc": {"holdings": -req.amount, "total_sold": req.amount, "total_earned": total_value},
                 "$set": {"updated_at": now}},
                upsert=True,
            )

        updated = await pcol.find_one({"user_id": req.user_id}, {"_id": 0})
        logger.info(f"Trade: {req.action} {req.amount} CO2C @ {price} user={req.user_id}")

        # ── Auto fraud analysis from real behavioral data ──────────────────────
        fraud_result = None
        try:
            from ml.feature_extractor import extract_user_features
            from ml.fraud_pipeline import analyze_transaction
            features = await extract_user_features(
                req.user_id, db,
                current_trade={
                    "total_value": total_value,
                    "amount":      req.amount,
                    "timestamp":   now,
                    "action":      req.action,
                }
            )
            fraud_result = analyze_transaction(features)
            await db["fraud_analyses"].insert_one({
                "transaction_id":  trade_id,
                "user_id":         req.user_id,
                "tx_amount_usd":   total_value,
                "credit_quantity": req.amount,
                "features":        features,
                **fraud_result,
                "created_at":      now,
            })
            logger.info(
                f"Fraud auto-analysis: user={req.user_id} "
                f"risk={fraud_result['risk_score']} level={fraud_result['risk_level']}"
            )
        except FileNotFoundError:
            pass  # Model not trained yet — silently skip
        except Exception as fa_exc:
            logger.warning(f"Auto fraud analysis skipped: {fa_exc}")

        return {
            "success": True,
            "trade":   {k: v for k, v in trade_doc.items() if k != "_id"},
            "portfolio": {
                "holdings":     updated.get("holdings",     0),
                "total_bought": updated.get("total_bought", 0),
                "total_sold":   updated.get("total_sold",   0),
            },
        }

    except HTTPException: raise
    except ValueError as ve:
        raise HTTPException(400, {"success": False, "message": str(ve), "code": "VALIDATION_ERROR"})
    except Exception as exc:
        logger.error(f"trade error: {exc}\n{traceback.format_exc()}")
        raise HTTPException(500, {"success": False, "message": "Trade failed.", "code": "TRADE_ERROR"})


@router.get("/portfolio/{user_id}")
async def get_portfolio(user_id: str, current_user: dict = Depends(get_current_user)):
    ensure_owner(current_user, user_id)
    try:
        user_id = user_id.strip()
        if not user_id:
            raise HTTPException(400, {"success": False, "message": "Invalid user_id.", "code": "INVALID_USER_ID"})

        db    = await get_db()
        doc   = await db[Collections.PORTFOLIO].find_one({"user_id": user_id}, {"_id": 0})
        price = await _current_price()

        if not doc:
            return {"success": True, "user_id": user_id, "holdings": 0, "market_value": 0,
                    "current_price": price, "total_bought": 0, "total_sold": 0,
                    "total_spent": 0, "total_earned": 0, "unrealised_pnl": 0, "recent_trades": []}

        holdings    = float(doc.get("holdings",    0))
        total_spent = float(doc.get("total_spent", 0))
        mkt_value   = round(holdings * price, 4)
        pnl         = round(mkt_value - total_spent, 4)

        recent = await db[Collections.TRADES].find(
            {"user_id": user_id}, {"_id": 0}
        ).sort("timestamp", DESCENDING).limit(20).to_list(length=20)

        return {
            "success":        True,
            "user_id":        user_id,
            "holdings":       holdings,
            "market_value":   mkt_value,
            "current_price":  price,
            "total_bought":   doc.get("total_bought", 0),
            "total_sold":     doc.get("total_sold",   0),
            "total_spent":    total_spent,
            "total_earned":   doc.get("total_earned", 0),
            "unrealised_pnl": pnl,
            "recent_trades":  recent,
            "updated_at":     doc.get("updated_at"),
        }

    except HTTPException: raise
    except Exception as exc:
        logger.error(f"get_portfolio error: {exc}\n{traceback.format_exc()}")
        raise HTTPException(500, {"success": False, "message": "Failed to fetch portfolio.", "code": "PORTFOLIO_ERROR"})


@router.get("/trades")
async def get_recent_trades(limit: int = Query(default=50, ge=1, le=500)):
    try:
        db     = await get_db()
        trades = await db[Collections.TRADES].find(
            {}, {"_id": 0, "user_id": 0}   # strip user_id from public feed
        ).sort("timestamp", DESCENDING).limit(limit).to_list(length=limit)

        return {"success": True, "count": len(trades), "trades": trades}
    except Exception as exc:
        logger.error(f"get_recent_trades error: {exc}\n{traceback.format_exc()}")
        raise HTTPException(500, {"success": False, "message": "Failed to fetch trades.", "code": "TRADES_ERROR"})
