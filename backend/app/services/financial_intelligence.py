"""
Financial Intelligence Engine
Subscription detection, spending analysis, zombie cost alerts
"""
from typing import List, Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, func, desc
from app.models.financial import Transaction, Subscription, TransactionType, Budget
from collections import defaultdict
import re


class FinancialIntelligence:
    """
    Intelligent financial tracking and analysis
    """

    def __init__(self, db: AsyncSession):
        self.db = db

    async def detect_subscriptions(
        self, user_id: int, lookback_days: int = 90
    ) -> List[Subscription]:
        """
        Automatically detect recurring subscriptions from transactions
        """
        lookback_date = datetime.utcnow() - timedelta(days=lookback_days)

        # Get all transactions
        query = (
            select(Transaction)
            .where(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.transaction_date >= lookback_date,
                    Transaction.transaction_type == TransactionType.EXPENSE,
                )
            )
            .order_by(Transaction.transaction_date)
        )
        result = await self.db.execute(query)
        transactions = result.scalars().all()

        # Group by merchant and amount
        merchant_amounts = defaultdict(list)

        for txn in transactions:
            key = (txn.merchant, round(txn.amount, 2))
            merchant_amounts[key].append(txn)

        # Detect recurring patterns
        detected_subscriptions = []

        for (merchant, amount), txns in merchant_amounts.items():
            if len(txns) < 2:
                continue

            # Check if transactions are roughly evenly spaced
            dates = [t.transaction_date for t in txns]
            dates.sort()

            intervals = []
            for i in range(1, len(dates)):
                interval_days = (dates[i] - dates[i - 1]).days
                intervals.append(interval_days)

            if not intervals:
                continue

            avg_interval = sum(intervals) / len(intervals)

            # Determine billing cycle
            billing_cycle = None
            if 28 <= avg_interval <= 31:
                billing_cycle = "monthly"
            elif 7 <= avg_interval <= 8:
                billing_cycle = "weekly"
            elif 360 <= avg_interval <= 370:
                billing_cycle = "yearly"

            if billing_cycle:
                # Check if this subscription already exists
                existing_query = select(Subscription).where(
                    and_(
                        Subscription.user_id == user_id,
                        Subscription.merchant == merchant,
                        Subscription.is_active == True,
                    )
                )
                existing_result = await self.db.execute(existing_query)
                existing_sub = existing_result.scalar_one_or_none()

                if not existing_sub:
                    # Create new subscription
                    subscription = Subscription(
                        user_id=user_id,
                        name=merchant or "Unknown Service",
                        merchant=merchant,
                        amount=amount,
                        billing_cycle=billing_cycle,
                        start_date=dates[0],
                        next_billing_date=dates[-1] + timedelta(days=int(avg_interval)),
                        is_active=True,
                        detected_automatically=True,
                        detection_confidence=min(1.0, len(txns) / 6),
                        related_transaction_ids=[t.id for t in txns],
                    )

                    self.db.add(subscription)
                    detected_subscriptions.append(subscription)

        await self.db.flush()

        return detected_subscriptions

    async def calculate_zombie_scores(self, user_id: int) -> List[Subscription]:
        """
        Calculate zombie scores for subscriptions
        Based on usage frequency vs cost
        """
        # Get all active subscriptions
        query = select(Subscription).where(
            and_(Subscription.user_id == user_id, Subscription.is_active == True)
        )
        result = await self.db.execute(query)
        subscriptions = result.scalars().all()

        zombie_subscriptions = []

        for sub in subscriptions:
            zombie_score = 0.0

            # Factor 1: Time since last use
            if sub.last_used_date:
                days_since_use = (datetime.utcnow() - sub.last_used_date).days
                if days_since_use > 90:
                    zombie_score += 0.4
                elif days_since_use > 30:
                    zombie_score += 0.2
            else:
                # Never used!
                zombie_score += 0.5

            # Factor 2: Usage frequency
            if sub.estimated_usage_per_month is not None:
                if sub.estimated_usage_per_month == 0:
                    zombie_score += 0.3
                elif sub.estimated_usage_per_month < 2:
                    zombie_score += 0.2

            # Factor 3: Cost (higher cost = more important to flag)
            monthly_cost = sub.amount
            if sub.billing_cycle == "yearly":
                monthly_cost = sub.amount / 12

            if monthly_cost > 20:
                zombie_score += 0.1  # Slight boost for expensive subs

            sub.zombie_score = min(1.0, zombie_score)

            if zombie_score > 0.5:  # Threshold for flagging
                if not sub.zombie_flagged_date:
                    sub.zombie_flagged_date = datetime.utcnow()
                zombie_subscriptions.append(sub)

        await self.db.flush()

        return zombie_subscriptions

    async def categorize_transaction(
        self, transaction: Transaction
    ) -> Tuple[str, float]:
        """
        Automatically categorize a transaction
        Returns (category, confidence)
        """
        merchant = (transaction.merchant or "").lower()
        description = (transaction.description or "").lower()

        # Simple rule-based categorization
        # Could be replaced with ML model
        categories = {
            "food": ["restaurant", "cafe", "grocery", "food", "doordash", "ubereats"],
            "transport": ["uber", "lyft", "gas", "fuel", "parking", "metro", "transit"],
            "health": ["pharmacy", "doctor", "hospital", "gym", "fitness", "health"],
            "entertainment": ["netflix", "spotify", "hulu", "cinema", "movie", "game"],
            "shopping": ["amazon", "store", "shop", "mall", "retail"],
            "utilities": ["electric", "water", "gas", "internet", "phone", "utility"],
            "housing": ["rent", "mortgage", "insurance", "repair"],
        }

        text = merchant + " " + description

        for category, keywords in categories.items():
            for keyword in keywords:
                if keyword in text:
                    return category, 0.8  # High confidence for rule match

        return "other", 0.3  # Low confidence for unknown

    async def get_spending_insights(
        self, user_id: int, period_days: int = 30
    ) -> Dict[str, Any]:
        """
        Get spending insights for a period
        """
        start_date = datetime.utcnow() - timedelta(days=period_days)

        # Get transactions
        query = (
            select(Transaction)
            .where(
                and_(
                    Transaction.user_id == user_id,
                    Transaction.transaction_date >= start_date,
                    Transaction.transaction_type == TransactionType.EXPENSE,
                )
            )
        )
        result = await self.db.execute(query)
        transactions = result.scalars().all()

        # Calculate totals
        total_spent = sum(t.amount for t in transactions)

        # By category
        by_category = defaultdict(float)
        for txn in transactions:
            category = txn.category or "uncategorized"
            by_category[category] += txn.amount

        # Top merchants
        by_merchant = defaultdict(float)
        for txn in transactions:
            if txn.merchant:
                by_merchant[txn.merchant] += txn.amount

        top_merchants = sorted(
            by_merchant.items(), key=lambda x: x[1], reverse=True
        )[:10]

        # Daily average
        daily_average = total_spent / period_days if period_days > 0 else 0

        # Get subscriptions total
        subs_query = select(Subscription).where(
            and_(Subscription.user_id == user_id, Subscription.is_active == True)
        )
        subs_result = await self.db.execute(subs_query)
        subscriptions = subs_result.scalars().all()

        monthly_subscription_cost = sum(
            (s.amount if s.billing_cycle == "monthly" else s.amount / 12)
            for s in subscriptions
        )

        return {
            "period_days": period_days,
            "total_spent": total_spent,
            "daily_average": daily_average,
            "by_category": dict(by_category),
            "top_merchants": top_merchants,
            "total_transactions": len(transactions),
            "monthly_subscription_cost": monthly_subscription_cost,
            "active_subscriptions": len(subscriptions),
        }

    async def check_budgets(self, user_id: int) -> List[Dict[str, Any]]:
        """
        Check all budgets and return alerts
        """
        # Get active budgets
        query = select(Budget).where(
            and_(Budget.user_id == user_id, Budget.is_active == True)
        )
        result = await self.db.execute(query)
        budgets = result.scalars().all()

        alerts = []

        for budget in budgets:
            # Calculate current spend for the period
            if budget.period == "monthly":
                period_start = datetime.utcnow().replace(day=1)
            elif budget.period == "weekly":
                period_start = datetime.utcnow() - timedelta(days=7)
            else:
                period_start = datetime.utcnow().replace(month=1, day=1)

            # Get spending for category in period
            txn_query = (
                select(func.sum(Transaction.amount))
                .where(
                    and_(
                        Transaction.user_id == user_id,
                        Transaction.category == budget.category,
                        Transaction.transaction_date >= period_start,
                        Transaction.transaction_type == TransactionType.EXPENSE,
                    )
                )
            )
            spend_result = await self.db.execute(txn_query)
            current_spend = spend_result.scalar() or 0.0

            budget.current_spend = current_spend

            # Check if over threshold
            percent_used = current_spend / budget.amount if budget.amount > 0 else 0

            if percent_used >= budget.alert_threshold and not budget.alert_sent:
                alerts.append({
                    "budget_id": budget.id,
                    "category": budget.category,
                    "amount": budget.amount,
                    "current_spend": current_spend,
                    "percent_used": percent_used,
                    "status": "over_budget" if percent_used >= 1.0 else "approaching_limit",
                })
                budget.alert_sent = True

        await self.db.flush()

        return alerts
