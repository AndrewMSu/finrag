from pydantic import BaseModel
from enum import Enum

class Sentiment(Enum):
    positive = "positive"
    negative = "negative"
    neutral = "neutral"

class QueryResponse(BaseModel):
    company: str
    company_ticker: str
    summary: str
    sentiment: Sentiment
    risks: list[str]

class ErrorResponse(BaseModel):
    error: str
    detail: str