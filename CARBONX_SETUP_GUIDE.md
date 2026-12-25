# CarbonX 2.0 — Setup Guide

## Prerequisites
- Python 3.12+
- Node.js 18+
- MongoDB Atlas account (connection string in .env)

## Backend Setup

```zsh
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create `backend/.env` (see `.env.example`):
```
MONGODB_URI=<your-mongodb-connection-string>
MONGODB_DB_NAME=carbonx
JWT_SECRET=<generate with: python3 -c "import secrets; print(secrets.token_hex(32))">
GROQ_API_KEY=<your-groq-key>
GROQ_MODEL=openai/gpt-oss-120b
```

Start backend:
```zsh
python -m uvicorn main:app --reload --port 8000
```

## ML Model Training (first time)

```zsh
# In another terminal, with venv active:
curl -X POST http://localhost:8000/api/prediction/train
curl -X POST http://localhost:8000/api/fraud/train
```
Or run directly:
```zsh
python -c "from ml.price_pipeline import train_price_model; train_price_model()"
python -c "from ml.fraud_pipeline import train_fraud_model; train_fraud_model()"
```

## Frontend Setup

```zsh
npm install
npm run dev
```
Opens at `http://localhost:3000`

## Environment Variables

### Backend (.env)
| Variable | Required | Description |
|----------|----------|-------------|
| MONGODB_URI | ✅ | MongoDB Atlas connection string |
| MONGODB_DB_NAME | ✅ | Database name (default: carbonx) |
| JWT_SECRET | ✅ | JWT signing secret |
| JWT_ALGORITHM | Optional | HS256 (default) |
| JWT_EXPIRY_MINUTES | Optional | 60 (default) |
| JWT_REFRESH_DAYS | Optional | 7 (default) |
| BCRYPT_ROUNDS | Optional | 12 (default) |
| GROQ_API_KEY | ✅ | Groq API key for AI features |
| GROQ_MODEL | Optional | openai/gpt-oss-120b (default) |
| CARBON_CREDIT_BASE_PRICE | Optional | 12.34 (default) |
| ALLOWED_ORIGINS | Optional | CORS origins |
| DEBUG | Optional | false (default) |
| LOG_LEVEL | Optional | INFO (default) |
| ML_MODELS_DIR | Optional | ./ml/models (default) |
| PRICE_DATA_DIR | Optional | ./ml/data (default) |
| RISK_GATE_LOW_MAX | Optional | 39 (default) |
| RISK_GATE_MED_MAX | Optional | 69 (default) |
| RISK_AUTO_HOLD_THRESHOLD | Optional | 70 (default) |

### Frontend (.env.local)
| Variable | Required | Description |
|----------|----------|-------------|
| NEXT_PUBLIC_API_BASE | ✅ | Backend URL (http://localhost:8000) |
| NEXT_PUBLIC_TEMPLATE_CLIENT_ID | ✅ | ThirdWeb client ID |
| GROQ_API_KEY | ✅ | Groq API key |
| NEXT_PUBLIC_CONTRACT_ADDRESS | Optional | Smart contract address |

## Accessing Dashboards
| Page | URL |
|------|-----|
| Price Prediction | /price-prediction |
| Fraud Detection | /fraud-detection |
| Sustainability | /sustainability |
| Risk Gate | /risk-gate |
| Audit Trail | /audit |
| Dashboard | /dashboard |
| Marketplace | /marketplace |
| Rewards | /rewards |

## Health Checks
- Frontend: `http://localhost:3000`
- Backend root: `http://localhost:8000/`
- Backend health: `http://localhost:8000/health`
- Backend ready: `http://localhost:8000/ready`
- MongoDB ping: included in /ready
