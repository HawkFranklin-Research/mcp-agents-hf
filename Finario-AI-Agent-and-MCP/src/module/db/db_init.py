from src.module.db.db import engine, Base
from src.module.finance.models import Account, Transaction, Subscription
from src.module.event.models import Event

import json
from sqlalchemy.exc import OperationalError
from src.module.db.db import engine, Base, SessionLocal
from src.module.finance.models import Account, Transaction, Subscription
from src.module.event.models import Event


def create_tables_and_seed():
    # Create tables if not exist
    try:
        Base.metadata.create_all(bind=engine)
    except OperationalError as e:
        print(f"Database connection failed: {e}")
        return
    session = SessionLocal()
    # Seed Accounts
    if session.query(Account).count() == 0:
        with open("src/module/finance/seed_accounts.json", "r") as f:
            accounts = json.load(f)
            for acc in accounts:
                tags = acc.get("tags")
                acc_obj = Account(
                    **{k: v for k, v in acc.items() if k != "tags"},
                    tags=json.dumps(tags) if tags else None,
                )
                session.add(acc_obj)
    # Seed Transactions
    if session.query(Transaction).count() == 0:
        with open("src/module/finance/seed_transactions.json", "r") as f:
            txs = json.load(f)
            for tx in txs:
                tags = tx.get("tags")
                tx_obj = Transaction(
                    **{k: v for k, v in tx.items() if k != "tags"},
                    tags=json.dumps(tags) if tags else None,
                )
                session.add(tx_obj)
    # Seed Subscriptions
    if session.query(Subscription).count() == 0:
        with open("src/module/finance/seed_subscriptions.json", "r") as f:
            subs = json.load(f)
            for sub in subs:
                tags = sub.get("tags")
                sub_obj = Subscription(
                    **{k: v for k, v in sub.items() if k != "tags"},
                    tags=json.dumps(tags) if tags else None,
                )
                session.add(sub_obj)
    # Seed Events
    if session.query(Event).count() == 0:
        with open("src/module/event/seed_events.json", "r") as f:
            events = json.load(f)
            for ev in events:
                tags = ev.get("tags")
                ev_obj = Event(
                    **{k: v for k, v in ev.items() if k != "tags"},
                    tags=json.dumps(tags) if tags else None,
                )
                session.add(ev_obj)
    session.commit()
    session.close()
