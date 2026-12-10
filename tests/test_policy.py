from stellar_sdk import Keypair
from app.services.stellar_service import evaluate_agent_policy

def test_policy_approves_valid_payment():
    src = Keypair.random().public_key
    dst = Keypair.random().public_key
    res = evaluate_agent_policy(src, dst, 25.0, "INV-2026-01", "Pago de API")
    assert res["approved"] is True

def test_policy_blocks_excess_amount():
    src = Keypair.random().public_key
    dst = Keypair.random().public_key
    res = evaluate_agent_policy(src, dst, 250.0, "INV-2026-02", "Pago excesivo")
    assert res["approved"] is False
