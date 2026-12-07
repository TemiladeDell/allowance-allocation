from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

from sqlalchemy import func, select

from database import SessionLocal
from models import Budget, CategoryAllocation, Transaction, User


DEMO_USER_NAME = "Demo Student"

CENTS = Decimal("0.01")

ALL_CATEGORIES = [
    "feeding",
    "internet",
    "transport",
    "emergency",
    "medical",
    "savings",
    "enjoyment",
    "debt_repayment"
]

SPENDABLE_CATEGORIES = [
    "feeding",
    "internet",
    "transport",
    "emergency",
    "medical",
    "enjoyment"
]


def money(value):
    try:
        amount = Decimal(str(value)).quantize(
            CENTS,
            rounding=ROUND_HALF_UP
        )
    except (InvalidOperation, ValueError):
        raise ValueError("Enter a valid money amount.")

    if not amount.is_finite():
        raise ValueError("Enter a finite money amount.")

    return amount


def get_or_create_demo_user():
    with SessionLocal() as session:
        existing_user = session.scalar(
            select(User).where(User.display_name == DEMO_USER_NAME)
        )

        if existing_user is not None:
            return existing_user.id

        demo_user = User(display_name=DEMO_USER_NAME)

        session.add(demo_user)
        session.commit()
        session.refresh(demo_user)

        return demo_user.id


def create_confirmed_budget(
    user_id,
    total_allowance,
    duration_days,
    feeding_balance,
    daily_feeding_budget,
    selected_allocations,
    savings_mode="reluctant",
    savings_rate=None
):
    total_allowance = money(total_allowance)
    feeding_balance = money(feeding_balance)
    daily_feeding_budget = money(daily_feeding_budget)

    if duration_days <= 0:
        raise ValueError("Budget duration must be greater than zero.")

    required_categories = [
        "internet",
        "transport",
        "emergency",
        "medical"
    ]

    for category in required_categories:
        if category not in selected_allocations:
            raise ValueError(f"Missing {category} allocation.")

    internet = money(selected_allocations["internet"])
    transport = money(selected_allocations["transport"])
    emergency = money(selected_allocations["emergency"])
    medical = money(selected_allocations["medical"])

    protected_total = internet + transport + emergency + medical

    if protected_total + feeding_balance != total_allowance:
        raise ValueError(
            "Category balances do not add up to the total allowance."
        )

    with SessionLocal() as session:
        user = session.get(User, user_id)

        if user is None:
            raise ValueError("User does not exist.")

        budget = Budget(
            allowance_amount=total_allowance,
            start_date=date.today(),
            duration_days=duration_days,
            remaining_days=duration_days,
            active_date=date.today(),
            savings_mode=savings_mode,
            savings_rate=savings_rate
        )

        budget.allocations.extend([
            CategoryAllocation(
                category="feeding",
                allocated_amount=feeding_balance,
                current_balance=feeding_balance,
                daily_limit=daily_feeding_budget,
                original_daily_limit=daily_feeding_budget
            ),
            CategoryAllocation(
                category="internet",
                allocated_amount=internet,
                current_balance=internet
            ),
            CategoryAllocation(
                category="transport",
                allocated_amount=transport,
                current_balance=transport
            ),
            CategoryAllocation(
                category="emergency",
                allocated_amount=emergency,
                current_balance=emergency
            ),
            CategoryAllocation(
                category="medical",
                allocated_amount=medical,
                current_balance=medical
            ),
            CategoryAllocation(
                category="savings",
                allocated_amount=Decimal("0"),
                current_balance=Decimal("0")
            ),
            CategoryAllocation(
                category="enjoyment",
                allocated_amount=Decimal("0"),
                current_balance=Decimal("0")
            ),
            CategoryAllocation(
                category="debt_repayment",
                allocated_amount=Decimal("0"),
                current_balance=Decimal("0")
            )
        ])

        user.budgets.append(budget)

        session.add(user)
        session.commit()
        session.refresh(budget)

        return budget.id


def get_budget_with_allocations(budget_id):
    with SessionLocal() as session:
        budget = session.get(Budget, budget_id)

        if budget is None:
            raise ValueError("Budget does not exist.")

        allocations = {}

        for allocation in budget.allocations:
            allocations[allocation.category] = {
                "allocated_amount": allocation.allocated_amount,
                "current_balance": allocation.current_balance,
                "daily_limit": allocation.daily_limit,
                "original_daily_limit": allocation.original_daily_limit
            }

        feeding = allocations["feeding"]

        spent_today = session.scalar(
            select(
                func.coalesce(func.sum(Transaction.amount), 0)
            ).join(
                CategoryAllocation,
                Transaction.category_allocation_id
                == CategoryAllocation.id
            ).where(
                CategoryAllocation.budget_id == budget.id,
                CategoryAllocation.category == "feeding",
                Transaction.transaction_type == "spending",
                Transaction.transaction_date == date.today()
            )
        )

        feeding["spent_today"] = money(spent_today)

        feeding["daily_available"] = (
            feeding["daily_limit"] - feeding["spent_today"]
        )

        return {
            "id": budget.id,
            "allowance_amount": budget.allowance_amount,
            "duration_days": budget.duration_days,
            "remaining_days": budget.remaining_days,
            "status": budget.status,
            "allocations": allocations
        }


def record_spending(budget_id, category, amount, description=None):
    if category not in SPENDABLE_CATEGORIES:
        raise ValueError("This category cannot be used for spending yet.")

    amount = money(amount)

    if amount <= 0:
        raise ValueError("Spending amount must be greater than zero.")

    with SessionLocal() as session:
        allocation = session.scalar(
            select(CategoryAllocation).where(
                CategoryAllocation.budget_id == budget_id,
                CategoryAllocation.category == category
            )
        )

        if allocation is None:
            raise ValueError("Category allocation does not exist.")

        if amount > allocation.current_balance:
            raise ValueError("Amount is greater than the available balance.")

        daily_available = None

        if allocation.daily_limit is not None:
            spent_today = session.scalar(
                select(
                    func.coalesce(func.sum(Transaction.amount), 0)
                ).where(
                    Transaction.category_allocation_id == allocation.id,
                    Transaction.transaction_type == "spending",
                    Transaction.transaction_date == date.today()
                )
            )

            if money(spent_today) + amount > allocation.daily_limit:
                raise ValueError(
                    "Amount is greater than the category daily limit."
                )
            daily_available = (
                allocation.daily_limit
                - money(spent_today)
                - amount
    )

        allocation.current_balance -= amount

        transaction = Transaction(
            amount=amount,
            description=description,
            transaction_type="spending"
        )

        allocation.transactions.append(transaction)

        session.commit()
        session.refresh(allocation)

        return {
            "category": allocation.category,
            "current_balance": allocation.current_balance,
            "daily_available": daily_available
        }