# Stellar PayGuard & Agent Policy Engine

Programmable policy guardrails and verifiable transaction execution for autonomous AI agents on **Stellar Testnet**.

## Endpoints
- `GET /health`: Service health check.
- `POST /wallets/testnet`: Creates and funds a new Stellar Testnet account via Friendbot.
- `GET /wallets/{public_key}`: Inspects Testnet account status and balances.
- `POST /policy/evaluate`: Evaluates amount limits, circular transfers, destination validity, and risk score before signing.
- `POST /payments/execute`: Enforces policy checks before signing and submitting a Testnet payment, logging decisions to `audit_log.jsonl`.

## Verified Stellar Testnet Evidence
- **Confirmed Transaction Hash:** `21fc4edc28c66baded60bcdb9133daa883544b38250347817e73ff92b881c472`
- **Explorer Link:** https://stellar.expert/explorer/testnet/tx/21fc4edc28c66baded60bcdb9133daa883544b38250347817e73ff92b881c472
- **Execution Details:** `15.5` XLM transfer with memo `FULL-ORBIT-01`, policy approved (`risk_score: 10`).

## Local Setup & Verification
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
pytest -v
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
