# CarbonX 2.0 — API Documentation

Base URL: `http://localhost:8000`

## Auth (M0)
| Method | Path | Description |
|--------|------|-------------|
| POST | /api/auth/signup | Register new user |
| POST | /api/auth/login | Login, returns access + refresh tokens |
| POST | /api/auth/refresh | Exchange refresh token for new access token |
| GET | /api/auth/me | Get current user (requires Bearer token) |
| POST | /api/auth/logout | Invalidate refresh token |

## Credits / Trading (M1)
| Method | Path | Description |
|--------|------|-------------|
| GET | /api/credits/price | Current carbon credit price + 24h stats |
| GET | /api/credits/price/history?hours=24 | OHLC price history |
| POST | /api/credits/trade | Buy or sell credits |
| GET | /api/credits/portfolio/{user_id} | User portfolio + P&L |
| GET | /api/credits/trades?limit=50 | Recent public trades |

## Price Prediction (M2 — ANN)
| Method | Path | Description |
|--------|------|-------------|
| POST | /api/prediction/train | Trigger ANN training (background) |
| GET | /api/prediction/forecast?days=30 | 30-day price forecast |
| GET | /api/prediction/history?limit=365 | Historical price data |
| GET | /api/prediction/metrics | Model evaluation metrics (RMSE, MAE) |
| GET | /api/prediction/model-status | Model status + version |

## Fraud Detection (M3 — Isolation Forest)
| Method | Path | Description |
|--------|------|-------------|
| POST | /api/fraud/train | Trigger IF training (background) |
| POST | /api/fraud/analyze | Analyze a transaction for fraud risk |
| GET | /api/fraud/alerts?limit=50 | Recent medium/high risk alerts |
| GET | /api/fraud/transactions/{tx_id} | Get analysis for specific transaction |
| GET | /api/fraud/metrics | Summary stats (total, high, medium, low) |
| GET | /api/fraud/model-status | Model status + F1/precision/recall |

## Sustainability (M4)
| Method | Path | Description |
|--------|------|-------------|
| POST | /api/sustainability/footprint | Record a footprint entry |
| GET | /api/sustainability/history?user_id=X | User's footprint history |
| GET | /api/sustainability/analytics?user_id=X | Aggregated analytics + monthly trends |
| GET | /api/sustainability/recommendations?user_id=X | Personalized recommendations |
| GET | /api/sustainability/score?user_id=X | Current sustainability score |

## Portfolio (M5)
| Method | Path | Description |
|--------|------|-------------|
| GET | /api/portfolio/overview?user_id=X | Holdings, market value, P&L, risk |
| GET | /api/portfolio/holdings?user_id=X | Raw holdings data |
| GET | /api/portfolio/performance?user_id=X | Trade history + realised P&L |
| GET | /api/portfolio/risk?user_id=X | Portfolio risk score (concentration, P&L, fraud) |
| GET | /api/portfolio/recommendations?user_id=X | Portfolio rebalancing suggestions |

## Risk Gate (M6)
| Method | Path | Description |
|--------|------|-------------|
| POST | /api/risk/assess | Compute composite risk, decide approve/hold |
| POST | /api/risk/decision | Auditor approve/reject a held transaction |
| GET | /api/risk/held?limit=50 | All held transactions (for auditor queue) |
| GET | /api/risk/history?user_id=X | Risk assessment history |
| GET | /api/risk/metrics | Summary (total, approved, held, rejected) |

## Audit Trail
| Method | Path | Description |
|--------|------|-------------|
| POST | /api/audit/log | Log a system event |
| GET | /api/audit/history?limit=100 | Query audit events |
| GET | /api/audit/stats | Event counts by type |
| GET | /api/audit/{event_id} | Get specific event |

## Rewards / EcoPoints
| Method | Path | Description |
|--------|------|-------------|
| POST | /api/rewards/update | Award EcoPoints for an action |
| GET | /api/rewards/user/{user_id} | User rewards profile |
| GET | /api/rewards/leaderboard | Global leaderboard |
| GET | /api/rewards/badges | All badge definitions |

## AI Features
| Method | Path | Description |
|--------|------|-------------|
| POST | /api/ai/carbon-calculator | Carbon footprint calculation (LangGraph) |
| POST | /api/ai/plastic-calculator | Plastic footprint analysis (LangGraph) |
| POST | /api/ai/event-planner | Sustainable event planning (LangGraph) |
| POST | /api/ai/chat | CarbonX chatbot with memory (LangChain) |
| GET | /api/ai/chat/{session_id}/history | Chat history |
| DELETE | /api/ai/chat/{session_id} | Clear chat session |

## Risk Gate Weights
| Module | Weight |
|--------|--------|
| M1 Transaction Integrity | 40% |
| M3 Fraud Score | 20% |
| M2 Market Volatility | 15% |
| M4 Sustainability Risk | 15% |
| M5 Portfolio Risk | 10% |

## Risk Levels
- **Low**: 0-39 (auto-approve)
- **Medium**: 40-69 (held for review)
- **High**: 70-100 (held, requires auditor approval)
