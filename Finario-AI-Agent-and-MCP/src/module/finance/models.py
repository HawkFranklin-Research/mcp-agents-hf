from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship
import datetime
from src.module.db.db import Base
from enum import Enum
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    DateTime,
    Enum as SQLEnum,
)


class TransactionType(Enum):
    income = "income"
    expense = "expense"
    transfer = "transfer"


class Account(Base):
    __tablename__ = "accounts"
    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    name = Column(String, unique=True, index=True)
    description = Column(String, nullable=True)
    balance = Column(Float, default=0.0)
    currency_code = Column(String, default="USD")
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))
    tags = Column(String, nullable=True)  # JSON string storing list of tags
    updated_at = Column(
        DateTime,
        default=datetime.datetime.now(datetime.timezone.utc),
        onupdate=datetime.datetime.now(datetime.timezone.utc),
    )
    transactions = relationship(
        "Transaction",
        back_populates="account",
        foreign_keys="Transaction.from_account_id",
    )


class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    transaction_type = Column(
        SQLEnum(TransactionType, name="transactiontype"),
        nullable=False,
        default=TransactionType.expense,
    )
    from_account_id = Column(Integer, ForeignKey("accounts.id"))
    to_account_id = Column(
        Integer, ForeignKey("accounts.id"), nullable=True
    )  # For transfers
    amount = Column(Float, default=0.0)
    tags = Column(String, nullable=True)  # JSON string storing list of tags
    date = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))
    description = Column(String)
    category = Column(
        String, nullable=False, default="other"
    )  # e.g., 'food', 'transport', 'utilities'
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))
    updated_at = Column(
        DateTime,
        default=datetime.datetime.now(datetime.timezone.utc),
        onupdate=datetime.datetime.now(datetime.timezone.utc),
    )
    account = relationship(
        "Account",
        back_populates="transactions",
        foreign_keys=[from_account_id],
    )
    to_account = relationship(
        "Account",
        foreign_keys=[to_account_id],
    )


class Subscription(Base):
    __tablename__ = "subscriptions"
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String)
    description = Column(String, nullable=True)
    amount = Column(Float, default=0.0)
    period = Column(
        String, nullable=False, default="monthly"
    )  # e.g., 'monthly', 'yearly'
    tags = Column(String, nullable=True)  # JSON string storing list of tags
    created_at = Column(DateTime, default=datetime.datetime.now(datetime.timezone.utc))
    updated_at = Column(
        DateTime,
        default=datetime.datetime.now(datetime.timezone.utc),
        onupdate=datetime.datetime.now(datetime.timezone.utc),
    )
