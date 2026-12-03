# AI Research & Structured Data Engine

A domain-agnostic, general-purpose AI research and structured data engine. It accepts natural-language research requirements, optional uploaded files (CSV/Excel/PDF) and authoritative URLs, performs disciplined multi-pass web research via Tavily with strict programmatic source policy enforcement, validates data, extracts field-level provenance, and outputs a formatted 3-tab Google Sheet.

---

## 🏗️ Architecture & Core Components

```
research_engine/
├── app.py                     # Streamlit web application entry point
├── requirements.txt           # Python dependencies
├── .env.example               # Template for environment credentials
│
├── config/                    # Centralized settings & environment loading
│   └── settings.py
├── models/                    # Pydantic data models
│   ├── research_plan.py       # Plan, FieldSpec, SourceRule, SearchMode
│   ├── research_result.py     # FieldResult, EntityResult, Metrics, Provenance
│   └── research_job.py        # Lifecycle job container with TTL
│
├── ingestion/                 # File readers
│   ├── csv_reader.py          # CSV parser & entity list extractor
│   ├── excel_reader.py        # Multi-sheet Excel parser
│   └── pdf_reader.py          # PyMuPDF text & entity extractor
│
├── planning/                  # AI Request interpretation & deterministic rules
│   ├── request_parser.py      # LLM structured prompt parser
│   ├── schema_generator.py    # Type validator generator
│   └── source_rules.py        # Programmatic source compliance gatekeeper
│
├── research/                  # Web research & discovery engine
│   ├── tavily_client.py       # Tavily Search API wrapper with rate-limits & credits
│   ├── cache.py               # Job-scoped search & URL memory cache
│   ├── url_discovery.py       # Entity official domain & subpage discovery
│   ├── search_strategy.py     # Primary pass -> gap analysis -> fallback -> advanced
│   └── orchestrator.py        # Concurrency management & progress tracking
│
├── extraction/                # Structured extraction
│   ├── schemas.py             # Raw extraction models
│   ├── normalizer.py          # Value formatting & cleaning
│   └── extractor.py           # LLM extraction with citation quotes & confidence
│
├── validation/                # Validation & Conflict Resolution
│   ├── validators.py          # Email, URL, % and range validators
│   ├── entity_matcher.py      # Domain token & title verification
│   ├── provenance.py          # Source authority classifier
│   └── conflicts.py           # Multi-source candidate resolver
│
├── storage/                   # Temporary state persistence
│   ├── mongodb.py             # MongoDB Atlas client with TTL index
│   └── job_repository.py      # Job CRUD & Done & Perfect deletion
│
├── sheets/                    # Google Sheets integration
│   ├── google_auth.py         # OAuth 2.0 flow & credentials management
│   ├── google_sheets.py       # 3-tab creation: Final Data, Audit, Review
│   └── formatting.py          # Frozen headers, auto-resize, filters & styling
│
├── ui/                        # Streamlit UI modules
│   ├── components.py          # CSS, KPI cards, badges
│   ├── research_form.py       # Main request & file upload form
│   ├── plan_view.py           # Interpreted plan approval screen
│   ├── progress_view.py       # Live progress bar & status updates
│   └── results_view.py        # Result preview, metrics, Done & Perfect cleanup
│
└── utils/                     # Shared utilities
    ├── helpers.py             # URL/name normalization, clean text
    ├── logging_config.py      # Structured logging setup
    └── retries.py             # Tenacity backoff decorators
```

---

## 🚀 Getting Started

### 1. Prerequisites
- Python 3.10+
- A Tavily Search API Key ([tavily.com](https://tavily.com))
- An LLM API Key (OpenAI or Google Gemini)
- (Optional) MongoDB Atlas database for job state
- (Optional) Google Cloud OAuth client credentials (`credentials.json`) for Google Sheets export

### 2. Installation

```bash
# Clone the repository
git clone <repo-url>
cd Search-Engine

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
# or: source venv/bin/activate  # Mac/Linux

# Install dependencies
pip install -r requirements.txt
```

### 3. Environment Configuration

Copy `.env.example` to `.env` and fill in your keys:

```bash
cp .env.example .env
```

Edit `.env`:
```env
# Tavily API
TAVILY_API_KEY=tvly-xxxxxxxxxxxxxxxxxxxxxxxx

# LLM Provider ("gemini" or "openai")
LLM_PROVIDER=gemini
LLM_API_KEY=your-gemini-or-openai-api-key
LLM_MODEL=gemini-2.0-flash

# MongoDB Atlas (Optional - defaults to localhost or in-memory fallback)
MONGODB_URI=mongodb+srv://user:password@cluster.xxxxx.mongodb.net/?retryWrites=true&w=majority
MONGODB_DB_NAME=research_engine

# Google OAuth Credentials file location (defaults to credentials.json in root)
GOOGLE_CREDENTIALS_PATH=credentials.json
GOOGLE_TOKEN_PATH=token.json
```

---

## 🔑 Service Integrations Setup

### 1. Tavily API Setup
1. Sign up at [https://tavily.com](https://tavily.com).
2. Generate an API Key in the dashboard.
3. Paste into `TAVILY_API_KEY` in `.env`.

### 2. Google Sheets & Drive API Setup (OAuth 2.0)
1. Go to [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project (e.g. `Research-Engine`).
3. Under **APIs & Services** > **Library**, enable:
   - **Google Sheets API**
   - **Google Drive API**
4. Under **APIs & Services** > **OAuth consent screen**:
   - Select **External**, fill in App name and developer email.
   - Add your email to **Test users**.
5. Under **APIs & Services** > **Credentials**:
   - Click **Create Credentials** > **OAuth client ID**.
   - Select **Desktop App**.
   - Download the JSON file and rename it to `credentials.json` in the root of this project.
6. The first time you export a Google Sheet, a browser window will open asking you to log into your Google account and grant permissions.

### 3. MongoDB Atlas Setup (Optional)
1. Sign up for a free M0 cluster at [MongoDB Atlas](https://www.mongodb.com/cloud/atlas).
2. Create a Database User with read/write access.
3. Whitelist your IP (or `0.0.0.0/0` for development).
4. Copy the connection string (e.g. `mongodb+srv://...`) into `MONGODB_URI` in `.env`.
5. Automatic TTL index will automatically clean up abandoned jobs after 24 hours.

---

## 💻 Running the Application

Launch the Streamlit app:

```bash
streamlit run app.py
```

Open your browser at `http://localhost:8501`.

---

## 🧪 Example Test Scenarios

### Test Scenario 1: Natural Language with Source Restrictions
Paste the following into the research text area:
> *"Find 5 extracurricular activities suitable for Grade 7–12 students in India. I need activity name, category, grade eligibility, age eligibility, location, online/offline, fee, organizer, official website, registration link and contact details. Use official organizer websites for eligibility, fees and registration. If those fields are unavailable on the official source, use N/A. Other discovery information may use web search."*

1. Click **Generate Research Plan**.
2. Verify that `eligibility`, `fee`, and `registration` have **Strict** source rules.
3. Click **START RESEARCH**.
4. Observe the progressive passes (Primary official pages -> Gap analysis -> Fallback only where permitted).
5. Review the resulting Google Sheet and click **DONE & PERFECT** to clean up temporary state.

### Test Scenario 2: File Upload (CSV of Entities)
1. Upload a CSV with a column of entity names (e.g. universities or companies).
2. Enter: *"Research tuition fees and acceptance rates for these universities from their official websites."*
3. The engine parses the entity list and researches each row concurrently.

---

## 🛡️ Design Principles & Guardrails
1. **Zero Hallucination Tolerance**: Values are only extracted when explicitly supported by retrieved text snippets with verbatim evidence.
2. **Deterministic Source Gatekeeping**: Strict rules are enforced programmatically in Python, not merely requested from the LLM.
3. **N/A by Rule**: When a permitted source does not contain the data, the system returns `N/A` rather than fabricating an answer.
4. **Temporary State**: Active research jobs are held in MongoDB with TTL and completely purged when you click "DONE & PERFECT".