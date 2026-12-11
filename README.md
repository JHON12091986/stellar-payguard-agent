# Stellar PayGuard & Agent Policy Engine

Programmable policy guardrails, risk scoring, and verifiable transaction execution for autonomous AI agents on **Stellar Testnet**.

## What It Does & Who It Is For
Autonomous AI agents can overspend, enter transfer loops, or send funds to malformed addresses if they sign transactions directly. **Stellar PayGuard** acts as a pre-signing policy gate and audit trail for developers building payment or treasury agents on Stellar.

## Architecture
- app/main.py: FastAPI REST API and interactive OpenAPI docs (/docs).
- app/models/schemas.py: Request/response validation schemas using Pydantic.
- app/services/stellar_service.py: Guardrail policy engine (MAX_SINGLE_TX_XLM = 100.0, anti-self-transfer, key validation, risk scoring), Friendbot Testnet funding, account inspection, stellar-sdk signing/submission, and append-only audit logging (audit_log.jsonl).
- tests/test_policy.py: Automated pytest suite verifying approved flows, blocks, risk penalties, and JSONL audit output.

## Verified Stellar Testnet Evidence
- Transaction Hash: 21fc4edc28c66baded60bcdb9133daa883544b38250347817e73ff92b881c472
- Explorer URL: https://stellar.expert/explorer/testnet/tx/21fc4edc28c66baded60bcdb9133daa883544b38250347817e73ff92b881c472
- Verified Parameters: 15.5 XLM transfer with memo FULL-ORBIT-01, approved by policy (risk_score: 10).

## How to Run
1. Install dependencies: pip install -r requirements.txt
2. Run tests: pytest -v
3. Start demo server: uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

## Honest Status (Finished vs. Planned)
- Finished and verified: Policy evaluation, Testnet wallet funding via Friendbot, account lookup, guarded Testnet payment execution, JSONL audit logging, and 6 passing pytest tests.
- Not yet implemented / planned: Mainnet deployment, multi-sig / smart-account delegation, and persistent external database storage.

## Security Note
Never commit secret keys (S...), .env files, or runtime logs. Built for Stellar Testnet demonstration.
