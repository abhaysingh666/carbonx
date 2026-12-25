# CarbonX: System Architecture and Methodology

CarbonX is a next-generation sustainability platform combining AI tools, carbon credit trading, and blockchain technology for environmental impact management. This document provides a comprehensive overview of the system architecture, underlying methodology, data flow, and technological choices.

---

## 1. System Architecture

The CarbonX architecture follows a modern, decoupled microservices pattern, separating the frontend presentation layer, AI-powered backend microservices, and decentralized blockchain networks.

### 1.1 High-Level Architecture Diagram
*(Conceptual)*

```
[ Client Layer ]
      │
      ├─ Web Browser (React/Next.js)
      ├─ Mobile Responsive View (Tailwind CSS)
      └─ Web3 Wallet (MetaMask)
      │
      ▼
[ API Gateway & Routing Layer (Next.js App Router) ]
      │
      ├─> Next.js API Routes (Serverless)
      │      └─> Groq AI Integration (LLaMA Models)
      │
      ├─> Python FastAPI Backend (Port 8000)
      │      └─> Advanced Data Processing / Future DB
      │
      └─> ThirdWeb / ethers.js
             └─> EVM-Compatible Blockchain Network
```

### 1.2 Core Components

#### A. Frontend (Client Tier)
- **Framework:** Next.js 14 with the App Router paradigm. This provides Server-Side Rendering (SSR) for SEO optimization, fast initial loads, and React Server Components.
- **State Management & UI:** React 18 with custom hooks. Styling is handled via Tailwind CSS combined with Framer Motion for smooth, interactive micro-animations.
- **Web3 Integration:** ThirdWeb SDK and Ethers.js are used to bridge the Web2 interface with Web3 data, enabling users to connect wallets (like MetaMask) and interact with smart contracts directly from the browser.

#### B. AI & Backend Services (Service Tier)
- **Next.js API Routes:** Serves as the primary conduit for AI requests. Integrates the **Groq SDK** to run sophisticated LLaMA models (e.g., `llama-3.3-70b-versatile`). These routes handle processing for:
  - AI Carbon Footprint Calculator
  - AI Plastic Footprint Analyzer
  - Sustainable Event Planner
  - Conversational FAQ Chatbot
- **FastAPI Backend:** A lightweight, high-performance Python backend built with FastAPI and Uvicorn. It is designed to handle computationally heavy tasks, external data integrations (like live crypto market APIs), and database operations.

#### C. Blockchain Layer (Decentralized Tier)
- **Smart Contracts:** Written in Solidity and managed via Hardhat. These contracts tokenize carbon credits, allowing for transparent, immutable ownership records and peer-to-peer trading.
- **Network:** Deployed on Ethereum or EVM-compatible Layer 2 networks to minimize gas fees while maintaining robust security.

---

## 2. Methodology

The development and operational methodology of CarbonX is driven by accuracy, transparency, and user empowerment.

### 2.1 Environmental Calculation Methodology
The core of CarbonX relies on precise footprint calculations powered by LLMs (Large Language Models) trained on standardized environmental data. 

1. **Data Ingestion:** The user inputs natural language descriptions of their business operations, event details, or lifestyle habits.
2. **AI Interpretation (Groq/LLaMA):** The AI extracts key metrics (e.g., energy consumption, transport type, waste volume).
3. **Standardized Factors:** The AI applies industry-standard emission factors (e.g., EPA, Defra, GHG Protocol):
   - Scope 1: Direct emissions (owned vehicles, facilities).
   - Scope 2: Indirect emissions (purchased electricity/heating).
   - Scope 3: Value chain emissions (supply chain, business travel).
4. **Structured Output:** The system returns deterministic JSON objects detailing total emissions (in $tCO_2e$), reduction strategies, and recommended carbon offsets.

### 2.2 Carbon Trading Mechanism
To combat "greenwashing" and ensure genuine environmental impact, the trading methodology relies on tokenization:

1. **Verification:** Carbon projects (e.g., reforestation, direct air capture) are verified by standard bodies like VCS or Gold Standard.
2. **Tokenization:** Verified credits are minted as non-fungible or fungible tokens on the blockchain. 
3. **Retirement:** When a user buys a credit to offset their footprint, the token can be "retired" (burned) on the blockchain, creating a permanent, auditable record that the carbon was offset.

### 2.3 Software Development Life Cycle (SDLC)
- **Containerization:** The platform utilizes Docker (`Dockerfile.frontend`, `Dockerfile.backend`, `Dockerfile.blockchain`) and `docker-compose` to ensure environment parity between development, staging, and production.
- **API First:** The separation of the Next.js frontend and FastAPI backend allows for independent scaling and modular upgrades.
- **Lazy Initialization:** AI clients and database connections are initialized per-request or lazily on the server side to prevent build-time failures and optimize serverless cold starts.

---

## 3. Data Flow Example: AI Carbon Calculator

1. **User Action:** User submits a prompt describing their business operations via the React frontend.
2. **API Request:** Frontend makes a `POST` request to `/api/ai-calculator`.
3. **AI Processing:** 
   - The Next.js API route validates the input.
   - The Groq SDK formats a strict system prompt demanding JSON output based on GHG Protocol standards.
   - The LLaMA model processes the text, calculates emissions using known factors, and returns a JSON payload.
4. **Response Delivery:** The backend parses the JSON, validates the presence of required fields (`totalEmissions`, `creditsNeeded`), and sends it back to the client.
5. **UI Update:** The React component updates state, triggering Framer Motion animations to reveal the data, charts, and actionable reduction strategies to the user.

---

## 4. Security and Compliance

- **Web3 Security:** Private keys are never stored on CarbonX servers. All transactions are signed locally by the user via their injected wallet provider (e.g., MetaMask).
- **API Security:** Environment variables (`.env`) protect API keys (Groq, Infura). Server-side API routes act as proxies so that AI and Web3 provider keys are never exposed to the client browser.
- **Fail-Safes:** API routes feature robust exception handling. If an AI rate limit is hit, the system gracefully falls back to deterministic sample calculations, ensuring zero downtime for the end user experience.
