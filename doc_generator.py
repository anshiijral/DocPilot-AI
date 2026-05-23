import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from code_analyzer import analyze_project, format_analysis_for_prompt

env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(dotenv_path=env_path)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found. Please check your .env file.")

client = genai.Client(api_key=api_key)

def prepare_code_context(files):
    code_context = ""

    for path, content in files.items():
        code_context += f"\n\n--- FILE: {path} ---\n"
        code_context += content[:3000]

    return code_context


def ask_ai(prompt):
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt
    )

    return response.text


def generate_readme(files):
    code_context = prepare_code_context(files)
    analysis = analyze_project(files)
    analysis_text = format_analysis_for_prompt(analysis)

    prompt = f"""
You are an expert technical documentation writer.

Generate a professional README.md for this codebase.

Include:
1. Project title
2. Project overview
3. Features
4. Tech stack
5. Folder structure
6. Installation steps
7. How to run
8. Usage examples
9. Future improvements

Project Analysis:
{analysis_text}

Codebase:
{code_context}
"""

    return ask_ai(prompt)


def generate_api_docs(files):
    code_context = prepare_code_context(files)
    analysis = analyze_project(files)
    analysis_text = format_analysis_for_prompt(analysis)

    prompt = f"""
You are an API documentation expert.

Generate API_DOCS.md from this codebase.

Include:
1. All detected API endpoints
2. HTTP methods
3. Purpose of each endpoint
4. Request body if visible
5. Response format if visible
6. Example request
7. Notes for developers

If no APIs are found, clearly say that no API endpoints were detected.

Project Analysis:
{analysis_text}

Codebase:
{code_context}
"""

    return ask_ai(prompt)


def generate_function_explanations(files):
    code_context = prepare_code_context(files)
    analysis = analyze_project(files)
    analysis_text = format_analysis_for_prompt(analysis)

    prompt = f"""
You are a senior developer explaining code to a beginner.

Generate FUNCTION_EXPLANATIONS.md.

For each important function/class, include:
1. Name
2. File name
3. Purpose
4. Inputs
5. Output
6. Simple beginner-friendly explanation

Project Analysis:
{analysis_text}

Codebase:
{code_context}
"""

    return ask_ai(prompt)


def generate_setup_guide(files):
    code_context = prepare_code_context(files)
    analysis = analyze_project(files)
    analysis_text = format_analysis_for_prompt(analysis)

    prompt = f"""
Generate SETUP_GUIDE.md for this project.

Include:
1. Prerequisites
2. Installation commands
3. Environment variables
4. How to run locally
5. Common setup errors
6. How to test if setup is successful

Project Analysis:
{analysis_text}

Codebase:
{code_context}
"""

    return ask_ai(prompt)


def generate_architecture_summary(files):
    code_context = prepare_code_context(files)
    analysis = analyze_project(files)
    analysis_text = format_analysis_for_prompt(analysis)

    prompt = f"""
Generate ARCHITECTURE_SUMMARY.md for this project.

Include:
1. High-level architecture
2. Main modules/files
3. Data flow
4. How different parts connect
5. Important dependencies
6. Explanation suitable for a new developer

Project Analysis:
{analysis_text}

Codebase:
{code_context}
"""

    return ask_ai(prompt)


def generate_changelog(files):
    code_context = prepare_code_context(files)

    prompt = f"""
Generate CHANGELOG.md for this codebase.

Include:
1. Summary of current functionality
2. Important modules
3. Developer-facing changes if detectable
4. Documentation sections that may need updates
5. Unknowns clearly marked

Codebase:
{code_context}
"""

    return ask_ai(prompt)


def generate_all_docs(files):
    return {
        "README.md": generate_readme(files),
        "API_DOCS.md": generate_api_docs(files),
        "FUNCTION_EXPLANATIONS.md": generate_function_explanations(files),
        "SETUP_GUIDE.md": generate_setup_guide(files),
        "ARCHITECTURE_SUMMARY.md": generate_architecture_summary(files),
        "CHANGELOG.md": generate_changelog(files)
    }