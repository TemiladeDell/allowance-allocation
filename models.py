from sqlalchemy import Column, BigInteger, DateTime, Numeric, Integer, Date, String
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class Budget(Base):
    __tablename__ = "budgets"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    allowance_amount = Column(Numeric(12, 2), nullable=False)
    start_date = Column(Date, nullable=False)
    duration_days = Column(Integer, nullable=False)
    remaining_days = Column(Integer, nullable=False)
    active_date = Column(Date, nullable=False)
    status = Column(String, nullable=False)
    savings_mode = Column(String, nullable=False)
    savings_rate = Column(Numeric(4, 2), nullable=True)
    pending_savings_mode = Column(String, nullable=True)
    pending_savings_rate = Column(Numeric(4, 2), nullable=True)
    pending_mode_date = Column(Date, nullable=True)
    last_savings_date = Column(Date, nullable=True)
    last_closed_date = Column(Date, nullable=True)
    savings_rule_version = Column(Integer, nullable=False)
    created_at = Column(DateTime, nullable=False)
