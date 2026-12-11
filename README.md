# Stellar PayGuard & Agent Policy Engine

Guardrails programables y ejecucion verificable para pagos de agentes IA en **Stellar Testnet**.

## Endpoints principales
- `GET /health`: Estado del servicio.
- `POST /wallets/testnet`: Creacion y fondeo de cuentas en Stellar Testnet via Friendbot.
- `GET /wallets/{public_key}`: Consulta de saldos y estado de cuenta en Testnet.
- `POST /policy/evaluate`: Evaluacion de reglas de gasto, riesgo y trazabilidad antes de firmar.
- `POST /payments/execute`: Ejecucion de pago en Stellar Testnet sujeta a validacion de politicas y registro de auditoria.

## Evidencia verificada en Stellar Testnet
- **Transaccion confirmada:** `21fc4edc28c66baded60bcdb9133daa883544b38250347817e73ff92b881c472`
- **Explorador:** https://stellar.expert/explorer/testnet/tx/21fc4edc28c66baded60bcdb9133daa883544b38250347817e73ff92b881c472
- **Parametros:** `15.5` XLM, memo `FULL-ORBIT-01`, politica aprobada (`risk_score: 10`).

## Ejecucion local y pruebas
1. Crear y activar entorno virtual `.venv` e instalar dependencias.
2. Ejecutar `pytest` para validar las reglas de politica.
3. Levantar la API con `uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`.
