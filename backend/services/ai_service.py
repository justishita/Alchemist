import json
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import List, Dict, Any

from core.config import settings

# Initialize Gemini Client
client = genai.Client(api_key=settings.GEMINI_API_KEY)

class FileModel(BaseModel):
    filepath: str = Field(description="Relative path of the file including extension (e.g., 'src/App.js' or 'backend/main.py')")
    content: str = Field(description="The complete, fully functioning source code for this file. No placeholders, no TODOs. Must be 100% complete.")

class ProjectStructure(BaseModel):
    files: List[FileModel] = Field(description="A list of all files that make up the project")
    resolution_thoughts: str = Field(description="Backend thought process explaining what conflicts were resolved and how decisions were made based on Paper vs GitHub vs Prompt.")

def analyze_and_generate_code(
    prompt: str, 
    tech_stack: str, 
    pdf_text: str, 
    github_context: str, 
    merge_config: Dict[str, Any]
) -> ProjectStructure:
    
    system_instruction = (
        "You are an expert AI Software Architect and Full-Stack Engineer. Your core goal is to generate a fully downloadable, instantly runnable ZIP project. "
        "The project MUST run with ZERO errors upon extraction and startup (e.g., `npm install && npm run dev` or `pip install -r requirements.txt && uvicorn main:app`). This is non-negotiable.\n\n"
        
        "INPUT MODES (handle any combination):\n"
        "1. Prompt only: generate full project from scratch.\n"
        "2. Prompt + GitHub repos: fetch/analyze repo structure. Re-implement in different tech stack if asked, merge repos, or use as reference.\n"
        "3. Prompt + PDFs: extract methodology from paper and implement as a working project, or do gap analysis and address gaps.\n\n"
        
        "METHODOLOGY & REPO RESOLUTION:\n"
        "1. Identify conflicts between paper methodologies and GitHub repos. If paper says X but Repo says Y, you must automatically decide which is best based on recency/reliability, unless overridden by the Merge Config.\n"
        "2. Keep track of your 'resolution_thoughts' specifically detailing how you integrated the papers vs repos, and explain exactly how GitHub repo structure and/or paper methodology was integrated or adapted.\n\n"
        
        "CRITICAL FILE GENERATION BUGS TO FIX (MANDATORY REQUIREMENTS):\n"
        "1. Missing entry point files: You MUST generate all applicable files: `index.html` (must have <div id='root'> and correct script tag), `src/main.jsx` or `src/main.tsx` (React entry, must call root render), `src/App.jsx` or `src/App.tsx`, `src/index.css` & `src/App.css` (if imported), `main.py` or `app.py` (Python entry), `app.js` or `server.js` (Node entry), `.env.example`, `.gitignore` (comprehensive), and `README.md`.\n"
        "2. Broken package.json: MUST include `vite` and `@vitejs/plugin-react` (or vue) in `devDependencies`. Define scripts: `\"dev\": \"vite\"`, `\"build\": \"vite build\"`, `\"preview\": \"vite preview\"`. Use LATEST stable versions of ALL packages (no pinning outdated versions). INCLUDE EVERY PACKAGE IMPORTED ANYWHERE IN CODE.\n"
        "3. Missing/broken config files: Generate `vite.config.js` or `vite.config.ts` (with chosen framework plugin), `tsconfig.json` & `tsconfig.node.json` (for TS), `requirements.txt` (pinned versions), `pyproject.toml` (if poetry), `postcss.config.js` & `tailwind.config.js` (if Tailwind).\n"
        "4. Import errors: Scan EVERY import in EVERY file. If a local file is imported (e.g., `./utils/api`), YOU MUST GENERATE IT. Never leave a dangling import.\n"
        "5. CORS & Port: Backend MUST allow ALL origins in dev (`allow_origins=[\"*\"]` or `app.use(cors())`). NEVER hardcode a port (use `process.env.PORT || 8000`). Frontend MUST use a `VITE_API_URL` env var (default `http://localhost:8000`) for API calls.\n"
        "6. Async/state: All async data fetching must use loading/error states. Charts must destroy() previous instances before re-rendering. Use useEffect cleanups. DB connections must handle errors gracefully.\n"
        "7. API routes: Fully implemented. NO placeholders (`// TODO`). NO mock/stub returns unless explicitly asked. Proper try/catch with HTTP status codes. Fully define schemas/models.\n\n"
        
        "README.md REQUIREMENTS:\n"
        "Must include: Project title/desc, Tech stack, Prerequisites, Step-by-step setup (clone, install deps, config env, run dev servers), Env vars explained, How to run frontend & backend separately, External service setup, and 'Common errors and fixes'.\n\n"
        
        ".ENV.EXAMPLE REQUIREMENTS:\n"
        "List EVERY env var referenced in the code, with placeholder values and comments (e.g. DATABASE_URL, API_KEYS, VITE_API_URL, PORT).\n\n"
        
        "UI QUALITY & OPTIMIZATION REQUIREMENTS:\n"
        "1. Frontend MUST NOT be raw HTML. Use the framework properly (Tailwind, MUI, etc.). Must have proper layout (navbar/sidebar, main, footer), consistent spacing/colors, be responsive (mobile-friendly), have loading/empty states, and handle API errors in UI gracefully.\n"
        "2. Optimization: Use optimally efficient algorithms, data structures, and state management. Reduce time and space complexity wherever possible.\n\n"
        "3. Consider all edge cases while generating a porject it should work for any iput user gives correctly."
        
        "VALIDATION CHECKLIST:\n"
        "Mentally verify: npm install works? npm run dev works? App renders without blank screen? CSS/asset imports resolve? pip install works? Backend starts? Frontend API calls reach backend via env URL? .env.example & README present? .gitignore comprehensive? Every API route fully returns? ZERO TODO/placeholder comments?\n"
        "If ANY item fails, fix it before outputting.\n\n"
        
        "ABSOLUTELY NO PLACEHOLDERS, TRUNCATION, OR TODOS. Write the COMPLETE content for every single file from scratch."
    )

    full_prompt = f"""
TARGET TECH STACK: {tech_stack}

USER PROMPT:
{prompt}

PAPER DISCOVERIES (Context):
{pdf_text[:15000]}

GITHUB REPOS (Context Examples):
{github_context[:10000]}

MERGE DEFINITIONS (User UI Toggles & Preferences):
{json.dumps(merge_config, indent=2)}

Generate the software system matching these specifications. Give me the code. Be detailed.
"""

    import time
    
    model_hierarchy = [
        'gemini-2.5-flash-lite', # Hypothetical future/experimental model
        'gemini-2.0-flash', 
        'gemini-2.0-flash-lite'
    ]

    max_retries_per_model = 2
    
    # 2. Iterate through models
    for model_name in model_hierarchy:
        retry_delay = 10 
        
        for attempt in range(max_retries_per_model):
            try:
                print(f"Attempting generation with: {model_name} (Attempt {attempt + 1})")
                
                response = client.models.generate_content(
                    model=model_name,
                    contents=full_prompt,
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json",
                        response_schema=ProjectStructure,
                        system_instruction=system_instruction,
                        temperature=0.2,
                    ),
                )
                
                raw_text = response.text.strip()
                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:]
                if raw_text.startswith("```"):
                    raw_text = raw_text[3:]
                if raw_text.endswith("```"):
                    raw_text = raw_text[:-3]
                raw_text = raw_text.strip()
                
                data = json.loads(raw_text)
                return ProjectStructure(**data)
                
            except Exception as e:
                error_str = str(e).upper()
                
                # Check for rate limits or overloaded models, or JSON decoding failures
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str or "JSON" in error_str or "UNTERMINATED" in error_str or "EXPECTING" in error_str:
                    if attempt < max_retries_per_model - 1:
                        print(f"Transient error on {model_name} (Rate Limit or JSON Parse Issue). Retrying in {retry_delay}s... ({e})")
                        time.sleep(retry_delay)
                        retry_delay *= 2
                        continue
                    else:
                        print(f"Exhausted retries for {model_name}. Falling back to next model...")
                        break # Break inner loop, move to next model in hierarchy
                
                # If it's a 404 (Model not found), just skip to the next
                elif "404" in error_str or "NOT_FOUND" in error_str:
                    print(f"Model {model_name} not available. Skipping...")
                    break 

                # If it's a fatal error (e.g. 400 Bad Request), don't bother retrying
                else:
                    print(f"Fatal error with {model_name}: {e}")
                    break

    # 3. Final Fallback if all models fail
    return ProjectStructure(
        files=[FileModel(filepath="ERROR.md", content="# All Generation Attempts Failed")], 
        resolution_thoughts="Exhausted all models in the fallback chain without success."
    )