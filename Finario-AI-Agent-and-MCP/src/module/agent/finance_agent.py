from smolagents import (
    CodeAgent,
    ToolCallingAgent,
    WebSearchTool,
    InferenceClientModel,
    OpenAIServerModel,
    tool,
    PromptTemplates,
    PlanningPromptTemplate,
    ManagedAgentPromptTemplate,
    FinalAnswerPromptTemplate,
)

from src.module.agent.model import openai_model, ollama_model, nebius_model
from src.module.agent.persona import get_fused_system_prompt
from src.module.finance.models import (
    Account,
    Transaction,
    TransactionType,
    Subscription,
)
from src.module.db.db import SessionLocal
from datetime import datetime, timedelta


@tool
def add_account(
    name: str,
    description: str = "",
    balance: float = 0.0,
    currency_code: str = "USD",
    tags: list[str] = None,
) -> str:
    """
    Add a new account to the system.

    Args:
        name (str): The name of the account.
        description (str, optional): Description of the account.
            Defaults to "".
        balance (float, optional): Initial balance for the account.
            Defaults to 0.0.
        currency_code (str, optional): Currency code (e.g., 'USD').
            Defaults to "USD".
        tags (list[str], optional): List of tags for the account.
            Defaults to None.

    Returns:
        str: Success or error message.
    """
    session = SessionLocal()
    try:
        account = Account(
            name=name,
            description=description,
            balance=balance,
            currency_code=currency_code,
            tags=",".join(tags) if tags else None,
        )
        session.add(account)
        session.commit()
        return (
            f"Account '{name}' added successfully with amount "
            f"{balance} {currency_code}."
        )
    except Exception as e:
        session.rollback()
        return f"Failed to add account: {e}"
    finally:
        session.close()


@tool
def get_accounts(name: str = "") -> str:
    """
    List all accounts in the system.

    Args:
        name (str, optional): Filter accounts by name (case-insensitive).
            Defaults to "".

    Returns:
        str: A formatted string listing all accounts with their IDs, names,
            balances, and currency codes.
    """
    session = SessionLocal()
    try:
        query = session.query(Account)
        if name:
            query = query.filter(Account.name.ilike(f"%{name}%"))
        accounts = query.all()
        if not accounts:
            return "No accounts found."
        result = [
            f"ID: {a.id}, Name: {a.name}, Balance: {a.balance} " f"{a.currency_code}"
            for a in accounts
        ]
        return "\n".join(result)
    except Exception as e:
        return f"Failed to fetch accounts: {e}"
    finally:
        session.close()


@tool
def update_account(
    account_id: int,
    name: str = None,
    description: str = None,
    balance: float = None,
    currency_code: str = None,
    tags: list[str] = None,
) -> str:
    """
    Update an existing account by ID.

    Before updating, call get_accounts to list all accounts and get the
    correct account_id.

    Args:
        account_id (int): The ID of the account to update.
        name (str, optional): New name for the account. Defaults to None.
        description (str, optional): New description. Defaults to None.
        balance (float, optional): New balance. Defaults to None.
        currency_code (str, optional): New currency code. Defaults to None.
        tags (list[str], optional): New list of tags. Defaults to None.

    Returns:
        str: Success or error message.
    """
    session = SessionLocal()
    try:
        account = session.query(Account).filter(Account.id == account_id).first()
        if not account:
            return f"Account with id {account_id} not found."
        if name is not None:
            account.name = name
        if description is not None:
            account.description = description
        if balance is not None:
            account.balance = balance
        if currency_code is not None:
            account.currency_code = currency_code
        if tags is not None:
            account.tags = ",".join(tags)
        session.commit()
        return f"Account '{account_id}' updated successfully."
    except Exception as e:
        session.rollback()
        return f"Failed to update account: {e}"
    finally:
        session.close()


@tool
def add_transaction(
    transaction_type: str,
    amount: float,
    from_account_id: int = 1,
    to_account_id: int = None,
    description: str = "",
    category: str = "other",
    tags: list[str] = None,
) -> str:
    """
    Add a new transaction. If type is 'transfer', to_account_id is required.
    Defaults from_account_id to 1 is not account name or id matches from previous account list

    Args:
        transaction_type (str): Type of transaction ('income', 'expense',
            'transfer').
        amount (float): Transaction amount.
        from_account_id (int): Source account ID.
        to_account_id (int, optional): Destination account ID (for transfers).
            Defaults to None.
        description (str, optional): Description of the transaction.
            Defaults to "".
        category (str, optional): Category of the transaction.
            Defaults to "other".
        tags (list[str], optional): List of tags for the transaction.
            Defaults to None.

    Returns:
        str: Success or error message.
    """
    session = SessionLocal()
    try:
        if transaction_type not in [t.value for t in TransactionType]:
            return f"Invalid transaction type: {transaction_type}"
        tx = Transaction(
            transaction_type=transaction_type,
            amount=amount,
            from_account_id=from_account_id,
            to_account_id=to_account_id,
            description=description,
            category=category,
            tags=",".join(tags) if tags else None,
        )
        session.add(tx)
        session.commit()
        return "Transaction added successfully."
    except Exception as e:
        session.rollback()
        return f"Failed to add transaction: {e}"
    finally:
        session.close()


@tool
def get_transactions(
    transaction_type: str = "all",
) -> str:
    """
    List transactions based on filter type or date range.

    Args:
        transaction_type (str, optional): 'income', 'expense', 'transfer', or 'all'.
            Defaults to 'all'.

    Returns:
        str: A formatted string listing transactions.
    """
    session = SessionLocal()
    try:
        query = session.query(Transaction)
        if transaction_type in ["income", "expense", "transfer"]:
            query = query.filter(Transaction.transaction_type == transaction_type)

        txs = query.order_by(Transaction.date.desc()).all()
        if not txs:
            return "No transactions found."
        result = [
            f"ID: {t.id}, Type: {t.transaction_type}, Amount: {t.amount}, "
            f"From: {t.from_account_id}, To: {t.to_account_id}, "
            f"Date: {t.date.strftime('%Y-%m-%d')}, Desc: {t.description}, "
            f"Category: {t.category}"
            for t in txs
        ]
        return "\n".join(result)
    except Exception as e:
        return f"Failed to fetch transactions: {e}"
    finally:
        session.close()


@tool
def get_subscriptions(
    name: str = None,
) -> str:
    """
    List subscriptions for a specific account or by name.

    Args:
        account_id (int, optional): Filter by account ID. Defaults to None.
        name (str, optional): Filter by subscription name (case-insensitive).
            Defaults to None.

    Returns:
        str: A formatted string listing subscriptions.
    """
    session = SessionLocal()
    try:
        query = session.query(Subscription)
        if name:
            query = query.filter(
                (Subscription.name.ilike(f"%{name}%"))
                | (Subscription.description.ilike(f"%{name}%"))
            )
        subs = query.all()
        if not subs:
            return "No subscriptions found."
        result = [
            f"ID: {s.id}, Name: {s.name}, Amount: {s.amount}, Period: {s.period}, Description: {s.description}, Tags: {s.tags}"
            for s in subs
        ]
        return "\n".join(result)
    except Exception as e:
        return f"Failed to fetch subscriptions: {e}"
    finally:
        session.close()


@tool
def add_subscription(
    name: str,
    description: str = "",
    amount: float = 0.0,
    period: str = "monthly",
    tags: list[str] = None,
) -> str:
    """
    Add a new subscription to an account.

    Args:
        name (str): The name of the subscription.
        description (str, optional): Description of the subscription. Defaults to "".
        amount (float, optional): Amount for the subscription. Defaults to 0.0.
        period (str, optional): Subscription period (e.g., 'monthly', 'yearly').
            Defaults to "monthly".
        tags (list[str], optional): List of tags for the subscription. Defaults to None.

    Returns:
        str: Success or error message.
    """
    session = SessionLocal()
    try:
        sub = Subscription(
            name=name,
            description=description,
            amount=amount,
            period=period,
            tags=",".join(tags) if tags else None,
        )
        session.add(sub)
        session.commit()
        return f"Subscription '{name}' added successfully."
    except Exception as e:
        session.rollback()
        return f"Failed to add subscription: {e}"
    finally:
        session.close()


def get_finance_agent(
    persona_key: str = "robot_assistant",
    level_key: str = "intermediate",
    model: InferenceClientModel = openai_model,
) -> ToolCallingAgent:
    """Create and return a finance agent with account and transaction tools."""
    return ToolCallingAgent(
        name="accounts_and_transactions_management",
        description="Runs and manage finance, accounts and transactions details, including adding, updating, and listing data for you. pass the complete user_query to be performed by the finance agent. Please NOTE that the argument name can be `task` also.",
        tools=[
            add_account,
            get_accounts,
            update_account,
            add_transaction,
            get_transactions,
            get_subscriptions,
            add_subscription,
        ],
        # provide_run_summary=True,
        model=model,
        verbosity_level=2,
        max_steps=2,
        stream_outputs=True,
        prompt_templates=PromptTemplates(
            system_prompt=get_fused_system_prompt(persona_key, level_key)
            + f"\nToday's date is {datetime.now().isoformat()}.",
            planning=PlanningPromptTemplate(
                initial_plan="",
                update_plan_pre_messages="",
                update_plan_post_messages="",
            ),
            managed_agent=ManagedAgentPromptTemplate(task="", report=""),
            final_answer=FinalAnswerPromptTemplate(
                pre_messages="",
                post_messages="",
            ),
        ),
    )
