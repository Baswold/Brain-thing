"""
Financial tracking models
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, ForeignKey, Float, Enum, Index
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.postgresql import JSONB, ARRAY
import enum
from app.db.base import Base


class TransactionType(str, enum.Enum):
    """Transaction types"""
    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"
    INVESTMENT = "investment"


class Transaction(Base):
    """
    Financial transactions
    """
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Transaction details
    transaction_type = Column(Enum(TransactionType), nullable=False, index=True)
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")

    # Categorization
    category = Column(String, index=True)  # food, transport, health, entertainment, etc.
    subcategory = Column(String)
    merchant = Column(String, index=True)

    # Description
    description = Column(Text)
    note = Column(Text)  # User's note

    # Time
    transaction_date = Column(DateTime, nullable=False, index=True)

    # Source
    source = Column(String)  # plaid, manual, stripe, etc.
    source_id = Column(String, unique=True)
    account_id = Column(String)

    # Tags & Linking
    tags = Column(ARRAY(String))
    related_subscription_id = Column(Integer, ForeignKey("subscriptions.id"))
    related_goal_id = Column(Integer, ForeignKey("goals.id"))

    # ML categorization
    auto_categorized = Column(Boolean, default=False)
    categorization_confidence = Column(Float)

    # Metadata
    metadata = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="transactions")

    __table_args__ = (
        Index('idx_user_date', 'user_id', 'transaction_date'),
        Index('idx_user_category', 'user_id', 'category'),
    )


class Subscription(Base):
    """
    Recurring subscriptions and payments
    Zombie cost detection
    """
    __tablename__ = "subscriptions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    # Subscription details
    name = Column(String, nullable=False)
    merchant = Column(String, index=True)
    category = Column(String)

    # Cost
    amount = Column(Float, nullable=False)
    currency = Column(String, default="USD")
    billing_cycle = Column(String)  # monthly, yearly, weekly

    # Dates
    start_date = Column(DateTime, nullable=False)
    next_billing_date = Column(DateTime, index=True)
    end_date = Column(DateTime)  # If cancelled

    # Status
    is_active = Column(Boolean, default=True, index=True)
    is_trial = Column(Boolean, default=False)
    trial_end_date = Column(DateTime)

    # Usage tracking
    last_used_date = Column(DateTime)
    usage_count = Column(Integer, default=0)
    estimated_usage_per_month = Column(Float)

    # Zombie detection
    zombie_score = Column(Float, default=0.0)  # 0-1, higher = more likely zombie
    zombie_flagged_date = Column(DateTime)

    # Detection
    detected_automatically = Column(Boolean, default=False)
    detection_confidence = Column(Float)

    # Related transactions
    related_transaction_ids = Column(ARRAY(Integer))

    metadata = Column(JSONB)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="subscriptions")

    __table_args__ = (
        Index('idx_user_active', 'user_id', 'is_active'),
        Index('idx_next_billing', 'next_billing_date'),
    )


class Budget(Base):
    """
    Budgets and spending limits
    """
    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)

    name = Column(String, nullable=False)
    category = Column(String, index=True)

    # Limits
    amount = Column(Float, nullable=False)
    period = Column(String)  # monthly, weekly, yearly

    # Current spend
    current_spend = Column(Float, default=0.0)
    last_reset = Column(DateTime)

    # Alerts
    alert_threshold = Column(Float, default=0.8)  # Alert at 80% by default
    alert_sent = Column(Boolean, default=False)

    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
