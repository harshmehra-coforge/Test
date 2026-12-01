"""
models.py
SQLAlchemy ORM models for Customer, Policy, Quote, Claim.
"""
from sqlalchemy import Column, String, Float, Date, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()

class Customer(Base):
    """Customer entity: id, name, address, email."""
    __tablename__ = 'customer'
    id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    address = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True)
    # TODO: Add relationship to policies, quotes

class Policy(Base):
    """Policy entity: id, customer_id, type, effective/expiry, status, premium."""
    __tablename__ = 'policy'
    id = Column(String, primary_key=True)
    customer_id = Column(String, ForeignKey('customer.id'))
    type = Column(String, nullable=False)
    effective_date = Column(Date, nullable=False)
    expiry_date = Column(Date, nullable=False)
    status = Column(String, nullable=False)
    premium = Column(Float, nullable=False)
    # TODO: Add relationship to customer, claims, quotes

class Quote(Base):
    """Quote entity: id, customer_id, type, requested_coverage, rated_premium, status, created_at."""
    __tablename__ = 'quote'
    id = Column(String, primary_key=True)
    customer_id = Column(String, ForeignKey('customer.id'))
    type = Column(String, nullable=False)
    requested_coverage = Column(Float, nullable=False)
    rated_premium = Column(Float, nullable=False)
    status = Column(String, nullable=False)
    created_at = Column(Date, nullable=False)
    # TODO: Add relationship to customer, policy

class Claim(Base):
    """Claim entity: id, policy_id, description, amount_claimed, date_of_loss, status."""
    __tablename__ = 'claim'
    id = Column(String, primary_key=True)
    policy_id = Column(String, ForeignKey('policy.id'))
    description = Column(String, nullable=False)
    amount_claimed = Column(Float, nullable=False)
    date_of_loss = Column(Date, nullable=False)
    status = Column(String, nullable=False)
    # TODO: Add relationship to policy
