"""
SQLAlchemy ORM models for Quote, Policy, Coverage, Claim.
"""
from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime, Text, Boolean
from sqlalchemy.orm import relationship
from database import Base
import datetime

class Quote(Base):
    __tablename__ = "quote"
    id = Column(Integer, primary_key=True, index=True)
    applicant_name = Column(String, nullable=False)
    state = Column(String, nullable=False)
    coverage_amount = Column(Float, nullable=False)
    term_years = Column(Integer, nullable=False)
    rate = Column(Float, nullable=False)
    status = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    policies = relationship("Policy", back_populates="quote")

class Policy(Base):
    __tablename__ = "policy"
    id = Column(Integer, primary_key=True, index=True)
    quote_id = Column(Integer, ForeignKey("quote.id"))
    policy_number = Column(String, nullable=False, unique=True)
    status = Column(String, nullable=False)
    issued_at = Column(DateTime, nullable=False)
    cancelled_at = Column(DateTime, nullable=True)
    quote = relationship("Quote", back_populates="policies")
    coverages = relationship("Coverage", back_populates="policy")
    claims = relationship("Claim", back_populates="policy")

class Coverage(Base):
    __tablename__ = "coverage"
    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policy.id"))
    type = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    deductible = Column(Float, nullable=True)
    is_active = Column(Boolean, nullable=False, default=True)
    policy = relationship("Policy", back_populates="coverages")

class Claim(Base):
    __tablename__ = "claim"
    id = Column(Integer, primary_key=True, index=True)
    policy_id = Column(Integer, ForeignKey("policy.id"))
    loss_type = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    submitted_at = Column(DateTime, default=datetime.datetime.utcnow)
    status = Column(String, nullable=False)
    policy = relationship("Policy", back_populates="claims")
