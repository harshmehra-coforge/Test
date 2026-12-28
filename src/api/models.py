"""
Pydantic and DB models for shortlink, user, stats, blacklist.
"""
from pydantic import BaseModel
from typing import Optional, Dict

class ShortLink(BaseModel):
    alias: str
    original_url: str
    owner_user_id: Optional[str]
    created_at: Optional[str]
    expires_at: Optional[str]
    status: str
    click_count: int = 0
    referrer_counts: Optional[Dict[str, int]] = None
    last_access_at: Optional[str]

class User(BaseModel):
    user_id: str
    email: str
    password_hash: Optional[str]
    created_at: Optional[str]
    last_login: Optional[str]

class BlacklistEntry(BaseModel):
    blocked_domain: str
    added_by: Optional[str]
    added_at: Optional[str]
