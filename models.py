from sqlalchemy import (
    Column, BigInteger, DateTime, Numeric, Integer,
    Date, String, ForeignKey, Text, text
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class User(Base):
    __tablename__ = "users"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    display_name = Column(String(100), nullable=False)
    created_at = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

    budgets = relationship(
        "Budget",
        back_populates="user",
        cascade="all, delete-orphan"
    )


class Budget(Base):
    __tablename__ = "budgets"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(
        BigInteger,
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    allowance_amount = Column(Numeric(12, 2), nullable=False)
    start_date = Column(Date, nullable=False)
    duration_days = Column(Integer, nullable=False)
    remaining_days = Column(Integer, nullable=False)
    active_date = Column(Date, nullable=False)
    savings_mode = Column(String, nullable=False)
    savings_rate = Column(Numeric(4, 2), nullable=True)
    pending_savings_mode = Column(String, nullable=True)
    pending_savings_rate = Column(Numeric(4, 2), nullable=True)
    pending_mode_date = Column(Date, nullable=True)
    last_savings_date = Column(Date, nullable=True)
    last_closed_date = Column(Date, nullable=True)
    allocations = relationship(
        "CategoryAllocation",
        back_populates="budget",
        cascade="all, delete-orphan"
    )
    user = relationship(
        "User",
        back_populates="budgets"
    )
    status = Column(
        String,
        nullable=False,
        server_default=text("'active'")
    )

    savings_rule_version = Column(
        Integer,
        nullable=False,
        server_default=text("2")
    )

    created_at = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )


class CategoryAllocation(Base):
    __tablename__ = "category_allocations"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    budget_id = Column(BigInteger, ForeignKey("budgets.id"), nullable=False)
    category = Column(String, nullable=False)
    daily_limit = Column(Numeric(12, 2), nullable=True)
    original_daily_limit = Column(Numeric(12, 2), nullable=True)
    budget = relationship(
        "Budget",
        back_populates="allocations"
    )

    transactions = relationship(
        "Transaction",
        back_populates="category_allocation",
        cascade="all, delete-orphan"
    )
    allocated_amount = Column(
        Numeric(12, 2),
        nullable=False,
        server_default=text("0")
    )

    current_balance = Column(
        Numeric(12, 2),
        nullable=False,
        server_default=text("0")
    )


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    category_allocation_id = Column(BigInteger, ForeignKey("category_allocations.id"), nullable=False)
    amount = Column(Numeric(12, 2), nullable=False)
    description = Column(Text, nullable=True)
    transaction_type = Column(String(30), nullable=False)
    category_allocation = relationship(
        "CategoryAllocation",
        back_populates="transactions"
    )
    transaction_date = Column(
        Date,
        nullable=False,
        server_default=text("CURRENT_DATE")
    )

    created_at = Column(
        DateTime,
        nullable=False,
        server_default=text("CURRENT_TIMESTAMP")
    )

