from fastapi import FastAPI
from app.models.schemas import (
    WalletCreateResponse,
    PolicyEvaluateRequest,
    PolicyEvaluateResponse,
    ExecutePaymentRequest,
)
from app.services.stellar_service import (
    create_and_fund_testnet_wallet,
    get_account_summary,
    evaluate_agent_policy,
    execute_guarded_payment,
)

app = FastAPI(
    title="Stellar PayGuard & Agent Policy Engine",
    description="Guardrails programables y ejecución verificable para pagos de agentes IA en Stellar Testnet.",
    version="0.1.0",
)

@app.get("/health")
def health():
    return {"status": "ok", "network": "STELLAR_TESTNET"}

@app.post("/wallets/testnet", response_model=WalletCreateResponse)
async def create_wallet():
    return await create_and_fund_testnet_wallet()

@app.get("/wallets/{public_key}")
def inspect_wallet(public_key: str):
    return get_account_summary(public_key)

@app.post("/policy/evaluate", response_model=PolicyEvaluateResponse)
def check_policy(req: PolicyEvaluateRequest):
    return evaluate_agent_policy(
        req.source_public_key,
        req.destination_public_key,
        req.amount_xlm,
        req.memo or "",
        req.agent_purpose,
    )

@app.post("/payments/execute")
def send_payment(req: ExecutePaymentRequest):
    return execute_guarded_payment(
        req.source_secret_key,
        req.destination_public_key,
        req.amount_xlm,
        req.memo or "",
        req.agent_purpose,
    )
