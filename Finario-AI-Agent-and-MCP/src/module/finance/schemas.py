from pydantic import BaseModel
import datetime
from enum import Enum


class TransactionType(str, Enum):
    INCOME = "income"
    EXPENSE = "expense"
    TRANSFER = "transfer"


class AccountModel(BaseModel):
    id: int
    name: str
    description: str | None = None
    balance: float
    currency_code: str
    tags: list[str] | None = None  # List of tags
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        orm_mode = True


class TransactionModel(BaseModel):
    id: int
    transaction_type: TransactionType | None = None
    from_account_id: int
    to_account_id: int | None = None
    amount: float
    date: datetime.datetime
    description: str
    category: str
    tags: list[str] | None = None  # List of tags
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        orm_mode = True


class SubscriptionModel(BaseModel):
    id: int
    account_id: int | None = None
    name: str
    description: str | None = None
    amount: float
    period: str
    tags: list[str] | None = None  # List of tags
    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        orm_mode = True
