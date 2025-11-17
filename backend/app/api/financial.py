"""
Financial Intelligence API endpoints
"""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from app.db.base import get_db
from app.services.financial_intelligence import FinancialIntelligence
from pydantic import BaseModel


router = APIRouter()


# Request/Response models
class SubscriptionResponse(BaseModel):
    id: int
    name: str
    merchant: Optional[str]
    amount: float
    billing_cycle: str
    is_active: bool
    zombie_score: float
    last_used_date: Optional[str]

    class Config:
        from_attributes = True


# Endpoints
@router.post("/subscriptions/detect")
async def detect_subscriptions(
    lookback_days: int = 90,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Automatically detect recurring subscriptions from transactions
    """
    engine = FinancialIntelligence(db)

    subscriptions = await engine.detect_subscriptions(user_id, lookback_days)

    await db.commit()

    return {
        "detected_count": len(subscriptions),
        "subscriptions": [
            SubscriptionResponse.model_validate(s) for s in subscriptions
        ],
    }


@router.post("/subscriptions/zombies")
async def detect_zombie_subscriptions(
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Calculate zombie scores and flag unused subscriptions
    """
    engine = FinancialIntelligence(db)

    zombies = await engine.calculate_zombie_scores(user_id)

    await db.commit()

    total_waste = sum(
        s.amount if s.billing_cycle == "monthly" else s.amount / 12 for s in zombies
    )

    return {
        "zombie_count": len(zombies),
        "monthly_waste_estimate": total_waste,
        "subscriptions": [SubscriptionResponse.model_validate(s) for s in zombies],
    }


@router.get("/insights")
async def get_spending_insights(
    period_days: int = 30,
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Get spending insights and analytics
    """
    engine = FinancialIntelligence(db)

    insights = await engine.get_spending_insights(user_id, period_days)

    return insights


@router.get("/budgets/check")
async def check_budgets(
    user_id: int = 1,  # TODO: Get from auth
    db: AsyncSession = Depends(get_db),
):
    """
    Check all budgets and return alerts
    """
    engine = FinancialIntelligence(db)

    alerts = await engine.check_budgets(user_id)

    await db.commit()

    return {
        "alert_count": len(alerts),
        "alerts": alerts,
    }
