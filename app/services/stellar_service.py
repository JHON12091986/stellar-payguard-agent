import json
from datetime import datetime, timezone
import httpx
from stellar_sdk import Keypair, Server, TransactionBuilder, Network, Asset
from stellar_sdk.exceptions import NotFoundError, BadRequestError

HORIZON_URL = "https://horizon-testnet.stellar.org"
FRIENDBOT_URL = "https://friendbot.stellar.org"
MAX_SINGLE_TX_XLM = 100.0

server = Server(horizon_url=HORIZON_URL)

def log_audit(event: dict) -> None:
    event["timestamp"] = datetime.now(timezone.utc).isoformat()
    with open("audit_log.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")

async def create_and_fund_testnet_wallet() -> dict:
    kp = Keypair.random()
    tx_hash = None
    funded = False
    async with httpx.AsyncClient(timeout=20.0) as client:
        resp = await client.get(FRIENDBOT_URL, params={"addr": kp.public_key})
        if resp.status_code == 200:
            data = resp.json()
            funded = True
            tx_hash = data.get("hash")
    result = {
        "public_key": kp.public_key,
        "secret_key": kp.secret,
        "network": "TESTNET",
        "funded": funded,
        "friendbot_tx_hash": tx_hash,
    }
    log_audit({"action": "wallet_created", "public_key": kp.public_key, "tx_hash": tx_hash})
    return result

def get_account_summary(public_key: str) -> dict:
    try:
        acc = server.accounts().account_id(public_key).call()
        return {
            "public_key": public_key,
            "sequence": acc.get("sequence"),
            "balances": acc.get("balances", []),
            "subentry_count": acc.get("subentry_count", 0),
        }
    except NotFoundError:
        return {"public_key": public_key, "error": "Account not found on Stellar Testnet"}

def evaluate_agent_policy(source_pk: str, dest_pk: str, amount_xlm: float, memo: str, purpose: str) -> dict:
    reasons = []
    risk_score = 10

    if source_pk == dest_pk:
        reasons.append("Self-transfer bloqueado por política anti-circularidad.")
        risk_score += 80

    if amount_xlm > MAX_SINGLE_TX_XLM:
        reasons.append(f"Monto ({amount_xlm} XLM) excede el límite por operación ({MAX_SINGLE_TX_XLM} XLM).")
        risk_score += 60

    try:
        Keypair.from_public_key(dest_pk)
    except Exception:
        reasons.append("Clave pública de destino inválida.")
        risk_score += 90

    if not memo or len(memo.strip()) == 0:
        reasons.append("Advertencia: transacción sin memo de trazabilidad.")
        risk_score += 15

    approved = amount_xlm <= MAX_SINGLE_TX_XLM and source_pk != dest_pk and risk_score < 70
    if approved and not reasons:
        reasons.append("Cumple todas las guardrails de gasto y trazabilidad.")

    return {
        "approved": approved,
        "risk_score": min(risk_score, 100),
        "reasons": reasons,
        "max_single_tx_xlm": MAX_SINGLE_TX_XLM,
    }

def execute_guarded_payment(source_secret: str, dest_pk: str, amount_xlm: float, memo: str, purpose: str) -> dict:
    source_kp = Keypair.from_secret(source_secret)
    policy = evaluate_agent_policy(source_kp.public_key, dest_pk, amount_xlm, memo or "", purpose)
    if not policy["approved"]:
        log_audit({"action": "payment_blocked", "source": source_kp.public_key, "dest": dest_pk, "policy": policy})
        return {"status": "BLOCKED_BY_POLICY", "policy": policy}

    source_account = server.load_account(source_kp.public_key)
    base_fee = server.fetch_base_fee()
    tx_builder = (
        TransactionBuilder(
            source_account=source_account,
            network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE,
            base_fee=base_fee,
        )
        .append_payment_op(destination=dest_pk, asset=Asset.native(), amount=f"{amount_xlm:.7f}")
        .set_timeout(30)
    )
    if memo:
        tx_builder.add_text_memo(memo[:28])

    tx = tx_builder.build()
    tx.sign(source_kp)
    try:
        response = server.submit_transaction(tx)
        tx_hash = response.get("hash")
        log_audit({"action": "payment_executed", "tx_hash": tx_hash, "amount_xlm": amount_xlm, "purpose": purpose})
        return {
            "status": "CONFIRMED",
            "tx_hash": tx_hash,
            "explorer_url": f"https://stellar.expert/explorer/testnet/tx/{tx_hash}",
            "policy": policy,
        }
    except BadRequestError as e:
        return {"status": "FAILED", "detail": str(e)}
