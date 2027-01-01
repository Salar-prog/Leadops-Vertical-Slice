from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List, Any

class UserBase(BaseModel):
    username: str

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: str
    is_active: bool

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class CampaignBase(BaseModel):
    name: str
    city: str
    category: str
    max_results: int = 25

class CampaignCreate(CampaignBase):
    pass

class Campaign(CampaignBase):
    id: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
