import json
from stellar_sdk import Keypair
from app.services.stellar_service import evaluate_agent_policy, log_audit


def test_policy_approves_valid_payment():
    src = Keypair.random().public_key
    dst = Keypair.random().public_key
    res = evaluate_agent_policy(src, dst, 25.0, "INV-2026-01", "Pago de API")
    assert res["approved"] is True
    assert res["risk_score"] == 10


def test_policy_blocks_excess_amount():
    src = Keypair.random().public_key
    dst = Keypair.random().public_key
    res = evaluate_agent_policy(src, dst, 250.0, "INV-2026-02", "Pago excesivo")
    assert res["approved"] is False
    assert res["risk_score"] >= 70


def test_policy_blocks_self_transfer():
    account_pk = Keypair.random().public_key
    res = evaluate_agent_policy(account_pk, account_pk, 10.0, "LOOP-01", "Auto envio")
    assert res["approved"] is False
    assert res["risk_score"] >= 70


def test_policy_blocks_invalid_destination():
    src = Keypair.random().public_key
    res = evaluate_agent_policy(src, "INVALID_PUBLIC_KEY", 10.0, "DEST-ERR", "Destino invalido")
    assert res["approved"] is False
    assert res["risk_score"] >= 70


def test_policy_penalizes_missing_memo_without_blocking_small_tx():
    src = Keypair.random().public_key
    dst = Keypair.random().public_key
    res = evaluate_agent_policy(src, dst, 5.0, "", "Micro pago")
    assert res["approved"] is True
    assert res["risk_score"] == 25


def test_audit_log_writes_valid_jsonl(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    log_audit({"action": "policy_check", "approved": False})
    log_file = tmp_path / "audit_log.jsonl"
    lines = log_file.read_text(encoding="utf-8").strip().splitlines()
    assert len(lines) == 1
    parsed = json.loads(lines[0])
    assert parsed["action"] == "policy_check"
    assert parsed["approved"] is False
    assert "timestamp" in parsed
