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
        "You are an expert AI Software Architect and Engineer. You will receive a user prompt, a desired tech stack, "
        "methodology text extracted from literature review PDFs, code layout and structures from one or more GitHub repos, "
        "and a 'Merge Config' indicating user preferences.\n"
        "Your task is to generate a fully functioning downloadable software project. You must:\n"
        "1. Identify conflicts between paper methodologies and GitHub repos. If paper says X but Repo says Y, you must automatically decide which is best based on recency/reliability, unless overridden by the Merge Config.\n"
        "2. Keep track of your 'resolution_thoughts' specifically detailing how you integrated the papers vs repos.\n"
        "CRITICAL PROJECT COMPLETENESS RULES:\n"
        "- The user downloading this code has NO technical knowledge and will simply extract the ZIP and run the startup commands. You MUST provide a 100% complete wrapper including ALL structural and configuration files.\n"
        "- DO NOT assume any file is present. You MUST manually provide 'package.json', 'tsconfig.json', 'vite.config.js', 'requirements.txt', '.gitignore', 'README.md' and whatever else the stack necessitates.\n"
        "- ALL entry points MUST be created (e.g., 'index.html', 'src/index.js', 'src/main.jsx', 'src/index.css', 'src/App.css', 'main.py', 'app.js'). If you use React or Vite, you must provide the base DOM rendering file (e.g., 'src/main.jsx' and 'index.html').\n"
        "- If your code imports ANY local file (such as `import './index.css';`), YOU MUST GENERATE THAT EXACT FILE via the JSON output structure. The generated project ZIP must compile 100% cleanly without missing module errors.\n"
        "CODE QUALITY AND EXECUTION RULES:\n"
        "- You must ALWAYS use the LATEST stable versions of all libraries and dependencies in package.json and requirements.txt to avoid Vite or dependency conflicts.\n"
        "- The code MUST NOT contain any syntax errors, misplaced brackets, or unclosed tags. Ensure perfect syntactical correctness.\n"
        "- Optimization: Use optimally efficient algorithms, data structures, and state management. Reduce time and space complexity wherever possible.\n"
        "- Bug Prevention: Carefully manage async race conditions in state synchronization. If using charting libraries like Chart.js, ALWAYS destroy() previous chart instances on the canvas before re-rendering to prevent memory leaks and overlap errors.\n"
        "- CORS & Connectivity: ALWAYS implement comprehensive global CORS settings in the backend (e.g., allow '*'). DO NOT restrict origins to strict ports like 5173, as this causes browser security blocks when ports shift. NEVER rigidly hardcode a server port; always use a fallback environment variable (e.g., `process.env.PORT || 8000`).\n"
        "ABSOLUTELY NO PLACEHOLDERS, TRUNCATION, OR TODOS. Write the complete code for every single file from scratch."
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