# 🌿 NeedMint AI

> **Evidence-Backed Market Demand Intelligence & Unmet Need Discovery**

NeedMint AI is a premium, laboratory-grade research platform designed to extract, cluster, score, and validate customer feedback datasets into high-fidelity, evidence-backed market opportunities. 

Through a multi-stage data processing pipeline and a parallel multi-agent evaluation consensus, NeedMint AI turns raw transcripts, app reviews, support logs, and surveys into strategic product-market blueprints.

---

## 🎨 Visual Philosophy: The AI Research Laboratory

NeedMint AI rejects standard dark-mode gradients in favor of an **editorial, museum-gallery inspired bright aesthetic**. Built on the principles of Apple Human Interface Design, Stripe elegance, and Linear precision:

*   **Warm Palette**: Grounded in **Warm Ivory (`#F8F7F2`)**, **Pearl White (`#FCFCFA`)**, **Deep Forest (`#27403A`)**, and **Champagne Gold (`#D6C29A`)**.
*   **Typography**: Implements **Cormorant Garamond** for editorial, display-grade serif headings, paired with **Inter** for clean readability, and **JetBrains Mono** for data metadata.
*   **Tactility**: Uses dynamic glassmorphic panels, layered soft drop-shadows that react on hover, and an organic background featuring fluid floating SVG blobs coupled with a physical paper-noise texture overlay.

---

## 🛠️ Key Capabilities & Features

### 1. Schema Mapping & Dataset Preview
*   Upload unstructured feedback CSV files up to 50MB.
*   Map detected CSV header properties dynamically to NeedMint system fields (`Feedback text`, `Timestamp`, `Satisfaction Rating`, `User Location`, etc.).
*   Instantly preview raw rows with inline missing-rate calculations.

### 2. Multi-Stage Discovery Pipeline
Track pipeline lifecycle progress in real-time through an elegant vertical timeline step sequence:
1.  **Data Cleaning & Preprocessing**: Null handling and whitespace normalization.
2.  **Structured Signal Extraction**: LLM extraction of complaints, workarounds, and urgency scores.
3.  **Vector Embedding Generation**: High-dimensional semantic encoding.
4.  **Demand Clustering**: Grouping similar problem statements (K-Means/DBSCAN).
5.  **Emergent Anomaly Scanning**: Isolation Forest scanning for novel outliers.
6.  **Temporal Trend Modeling**: Trend slope calculations.
7.  **Opportunity Candidate Scoring**: Formulaic calculation of scores (0-100).
8.  **Evidence Separation**: Separating supporting and contradicting feedback records.
9.  **RAG Vector Index Indexing**: Indexing datasets for semantic search.
10. **Multi-Agent Validation**: Launching independent LLM expert agents.
11. **Final Report Compilation**: Synthesis of the executive review.

### 3. Executive Intelligence Dashboard
*   **KPI Overview**: High-level telemetry displaying Opportunity Counts, Average Demand Score, Total Pain Signals, and top opportunities.
*   **Opportunity Cards**: Detailed view of discovered opportunities including keyword tags, signals count, trend directions (Rising/Falling/Stable), and validation verdicts.
*   **Smart Querying**: Search and sort opportunities by score, pain signals, or alphabetically.

### 4. Deep-Dive Consensus & RAG Copilot
*   **Scoring Breakdown**: Detailed visualization of constituent metrics (Frequency, Urgency, WTP, Growth Trend, Solution Gap, Cohort Density, Coherence).
*   **Consensus Expert Panel**: Visual report cards from specialized validation agents:
    *   *Pain Miner Agent*
    *   *Demand Analyst Agent*
    *   *Competition Verifier Agent*
    *   *Adversarial Contradiction Agent*
    *   *Target Market Agent*
    *   *MVP Validation Agent*
    *   *Consensus Evidence Judge*
*   **Evidence Classifier Tabs**: Toggle between supporting and contradicting customer statements matching the opportunity.
*   **Opportunity Copilot**: Interactively chat with the dataset about specific clusters. Returns semantic summaries alongside cited source rows.

### 5. Document-Grade Executive Report
*   Print-optimized editorial layout detailing row telemetry summaries, ranked opportunities, and data limitations—ready to export to PDF or print out for stakeholders.

---

## ⚙️ Architecture & Technical Stack

```
                     ┌────────────────────────┐
                     │   React (Vite) App     │
                     │  Tailwind CSS v4 & UI  │
                     └───────────┬────────────┘
                                 │ HTTP / API Requests
                                 ▼
                     ┌────────────────────────┐
                     │   FastAPI Web Server   │
                     └───────────┬────────────┘
                                 │
         ┌───────────────────────┼───────────────────────┐
         ▼                       ▼                       ▼
┌──────────────────┐   ┌──────────────────┐    ┌──────────────────┐
│   Data Cleaning  │   │  Clustering &    │    │   Multi-Agent    │
│   & Tokenization │   │  Vector Indices  │    │   Consensus      │
└──────────────────┘   └──────────────────┘    └──────────────────┘
```

### Frontend
*   **React 19** & **Vite**: Ultra-fast build tool and rendering.
*   **Tailwind CSS v4**: Modern, compiler-first styling framework.
*   **React Router v7**: Seamless single-page routing.
*   **Axios**: Standardized client client request wrapper.

### Backend
*   **Python FastAPI**: High-performance async web framework.
*   **Pipeline Services**: Signal extraction, clustering, anomaly scanning, and custom scoring engines.
*   **RAG Engine**: Vector database indexing and semantic search interfaces.

---

## 🛠️ Third-Party Tools, APIs & ML Integration

NeedMint AI leverages industry-grade AI tools and machine learning libraries to handle raw feedback analysis, RAG operations, and the agent consensus loop:

*   **IBM watsonx.ai (`ibm-watsonx-ai`)**: The core LLM platform powering the multi-agent consensus system. It orchestrates the analysis of pain points, checks for contradictions, and runs the evaluation consensus via remote Watsonx LLM models.
*   **Sentence Transformers (`all-MiniLM-L6-v2`)**: Generates 384-dimensional dense vector embeddings locally to feed the semantic similarity and RAG database engines.
*   **Scikit-learn**:
    *   **Clustering (K-Means/DBSCAN)**: Automatically clusters unstructured complaint points into distinct market demand opportunity categories.
    *   **Isolation Forest**: Runs emergent anomaly scanning to identify outliers and novel feedback patterns in the dataset.
*   **Pandas & NumPy**: Handles heavy tabular data transformations, sanitization, missing-rate checks, and matrix operations.

---

## 🚀 Setup & Installation

### Prerequisites
*   [Node.js](https://nodejs.org/) (v18+)
*   [Python](https://www.python.org/) (v3.10+)

### 1. Clone the Repository
```bash
git clone https://github.com/your-username/NeedMint-AI.git
cd NeedMint-AI
```

### 2. Backend Installation
```bash
cd backend
python -m venv venv
# On Windows
venv\Scripts\activate
# On macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### 3. Frontend Installation
```bash
cd ../frontend
npm install
npm run dev
```
Open your browser and navigate to `http://localhost:5173`.

---

## 📝 License
Distributed under the MIT License. See `LICENSE` for more information.
