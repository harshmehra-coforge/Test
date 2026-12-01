"""
App configuration module.
"""
import os

DB_PATH = os.getenv("DB_PATH", "./pnc_insurance.db")
