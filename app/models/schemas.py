from pydantic import BaseModel, Field
from typing import Optional, List

class WalletCreateResponse(BaseModel):
    public_key: str
    secret_key: str
    network: str = "TESTNET"
    funded: bool
    friendbot_tx_hash: Optional[str] = None

class PolicyEvaluateRequest(BaseModel):
    source_public_key: str = Field(..., min_length=56, max_length=56)
    destination_public_key: str = Field(..., min_length=56, max_length=56)
    amount_xlm: float = Field(..., gt=0)
    memo: Optional[str] = Field(default="", max_length=28)
    agent_purpose: str = Field(..., min_length=3)

class PolicyEvaluateResponse(BaseModel):
    approved: bool
    risk_score: int
    reasons: List[str]
    max_single_tx_xlm: float

class ExecutePaymentRequest(BaseModel):
    source_secret_key: str = Field(..., min_length=56, max_length=56)
    destination_public_key: str = Field(..., min_length=56, max_length=56)
    amount_xlm: float = Field(..., gt=0)
    memo: Optional[str] = Field(default="", max_length=28)
    agent_purpose: str = Field(..., min_length=3)
