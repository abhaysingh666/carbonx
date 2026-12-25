# CarbonX

CarbonX is a college project exploring carbon-credit marketplaces, sustainability tracking, machine-learning forecasts and fraud screening. It combines a Next.js interface, a FastAPI service, MongoDB persistence and Solidity contracts for a local EVM network.

## Features

- Account signup and JWT login, with trader, auditor and admin roles
- Carbon-credit demo ledger, portfolio views, rewards and sustainability records
- Carbon, plastic and event planning tools and a Groq-backed chatbot
- Neural-network price forecasts and Isolation Forest anomaly scoring
- Risk assessments, reviewer decisions and audit history
- ERC-1155 credit projects, issuance limits and marketplace listings

This is an educational prototype. The ledger and risk review are separate from on-chain settlement. Synthetic data and scores are for demonstration and have not been validated for real financial or environmental decisions. Do not use the project to handle real funds or issue real credits.

## Local setup

Requirements are Node.js 22, Python 3.12 and MongoDB 7 or a compatible MongoDB instance.

1. Install frontend dependencies.

   ```sh
   npm ci
   cp .env.example .env.local
   ```

2. Create a Python virtual environment and install dependencies.

   ```sh
   cd backend
   python -m venv .venv
   # Windows PowerShell
   .\.venv\Scripts\Activate.ps1
   # macOS/Linux instead
   # source .venv/bin/activate
   python -m pip install -r requirements-dev.txt
   cp .env.example .env
   ```

3. Set `MONGODB_URI` and a random `JWT_SECRET` of at least 32 characters in `backend/.env`. Generate a secret locally with `python -c "import secrets; print(secrets.token_hex(32))"`. Set `GROQ_API_KEY` there and in `.env.local` if you want AI features. Never commit these files.

4. Start the backend from the `backend` directory.

   ```sh
   python -m uvicorn main:app --reload --port 8000
   ```

5. Start the frontend from the repository root in another terminal.

   ```sh
   npm run dev
   ```

Open http://localhost:3000 and the API documentation at http://127.0.0.1:8000/docs.

## Roles and models

Sign up and log in through the website. New accounts are traders. To grant a trusted reviewer access, use your MongoDB administration tools to set the user's `role` field to `auditor` or `admin` in the `users` collection. Only administrators can manage models. Log in again after changing a role. The risk, fraud and audit dashboards require a reviewer account.

From the API docs, authorize with the access token returned by `POST /api/auth/login`. An admin can call `POST /api/prediction/train` and `POST /api/fraud/train`. Training runs in the background and writes local artifacts under `backend/ml/`. Check the model-status endpoints for completion. Price training uses `price_history.csv` if present, otherwise it generates synthetic data. The data import endpoint accepts CSV with `date` and `price` columns. Fraud training uses synthetic transactions.

## Smart contracts

```sh
cd smart_contracts
npm ci
npm test
npm run node
```

The local node runs on port 8545. Use a separate terminal for deployment. Local Hardhat accounts are disposable and must never be used on public networks. Contract addresses depend on the deployment. The Engine API is disabled unless a server-only `ENGINE_API_TOKEN` and Thirdweb credentials are configured. Keep that token out of browser code.

## Docker

Copy `.env.example` to `.env` at the repository root and set `JWT_SECRET` to a generated value. Then run `docker compose up --build`. This starts MongoDB, the API and the frontend. Add `--profile blockchain` for the local EVM node. For development mounts use `docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build`. Public frontend environment variables are embedded at build time.

## Verification

```sh
npm run build
cd backend
python -m pytest -q
cd ../smart_contracts
npm test
```

Backend tests do not require a running MongoDB instance. Contract compilation may download the Solidity compiler on first use.

## Project structure

- `src/app` and `src/components` contain the web interface and API routes.
- `backend/routers` contains the FastAPI endpoints.
- `backend/ml` contains training, inference and data management code.
- `smart_contracts` contains Solidity contracts, deployment scripts and tests.

## Attribution

This project is based on the MIT-licensed CarbonX source by Akshit Tiwari. The original copyright and license are retained in `LICENSE.md`. Original source: https://github.com/AkshitTiwarii/carbonx.
