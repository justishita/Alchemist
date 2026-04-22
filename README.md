# AI SDE Engine (Software Development Environment)

A custom, powerful AI-driven project generator acting like Cursor/Windsurf. It allows you to generate complete, deployable software bundles customized exactly to your liking by referencing multiple contextual pillars:
1. **Academic Literature (PDFs)**: Uses local papers to find literature gaps, best methodologies, or architectural patterns.
2. **GitHub Repos URLs**: Crawls existing source code architecture to borrow proven repository patterns.
3. **User Prompt**: Fills the specific application-level features required by the user.

## Features Included
- **Advanced Selective Merging UI**: Force the generation engine to use elements from specific sources (e.g. "Use Auth from Repo A, while mapping Database Schemas heavily from Paper B").
- **Thought Process Logging**: Traces and prints the deterministic conflict resolution pipeline safely to the Python Backend Terminal.
- **Automated Zipping**: Outputs entirely self-contained zip archives loaded with `requirements.txt` / `package.json` and perfectly compiled directories.
- **Tech Agnostic**: You define what system you want (React + Node vs FastAPI vs Java) in text, the LLM maps generation directly to it.
- **Premium Design System**: The frontend dashboard utilizes Tailwind CSS with full support for Light and Dark modes.

## Folder Structure

```
c:/Users/ishit/OneDrive/Desktop/projects/new
│── README.md                # Overview and instructions (This File)
│
├── frontend/                # React (Vite) Application
│   ├── package.json         # UI Dependencies
│   ├── tailwind.config.js   # Theming (Light/Dark mode)
│   ├── vite.config.js       # Bound Proxy to port 8000
│   └── src/                 # Main Dashboard codebase (App.jsx, Components)
│       └── components/      # InputForm, ResultZip, ProcessingLogs etc
│
└── backend/                 # FastAPI / Python Application
    ├── requirements.txt     # Python environment requirements
    ├── main.py              # Server routes and background task orchestrator
    ├── models.py            # Pydantic schemas tracking tasks and merge configs
    ├── core/                # Configuration via .env
    └── services/            # Essential pipeline capabilities
        ├── ai_service.py        # Gemini 2.0 Flash Lite execution
        ├── pdf_service.py       # PyPDF2 secure local text extraction
        ├── github_service.py    # Recursive API tree fetching
        └── generator_service.py # Output disk writing and Zipping module
```

## Setup & Running Instructions

The project uses `gemini-2.0-flash-lite`. You should have your `GEMINI_API_KEY` ready.
The application connects automatically to `mongodb://localhost:27017`. Ensure your local MongoDB daemon is running (although the backend is configured gracefully fail open if not available).

### Step 1: Start the Backend (Terminal 1)
Open a terminal in the root workspace and navigate to `backend/`.
```bash
cd backend
python -m venv venv

# Activate venv:
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt

# Export your API keys (you can also place them in a .env file inside backend/)
export GEMINI_API_KEY="your-gemini-key"

uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Step 2: Start the Frontend (Terminal 2)
Open another terminal and navigate to `frontend/`.
```bash
cd frontend
npm install
npm run dev
```

### Step 3: Use the Dashboard
Access the dashboard at `http://localhost:5173`. 
Upload PDFs, put in URLs, define your stack, configure the selective UI flags, and hit **Generate System**! Monitor the Python backend terminal to watch the exact thoughts and conflict resolutions as they happen.

## System Model Choice

The internal model runs natively on the lightweight and exceptionally fast **`gemini-2.0-flash-lite`** to ensure strict structural JSON conformance, avoiding token explosion errors while dealing with large codebase contexts.
