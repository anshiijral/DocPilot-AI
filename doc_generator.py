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


def split_generated_docs(output):
    docs = {
        "README.md": "",
        "API_DOCS.md": "",
        "FUNCTION_EXPLANATIONS.md": "",
        "SETUP_GUIDE.md": "",
        "ARCHITECTURE_SUMMARY.md": "",
        "CHANGELOG.md": ""
    }

    current_file = None

    for line in output.splitlines():
        clean_line = line.strip()

        if clean_line == "=== README.md ===":
            current_file = "README.md"
            continue

        elif clean_line == "=== API_DOCS.md ===":
            current_file = "API_DOCS.md"
            continue

        elif clean_line == "=== FUNCTION_EXPLANATIONS.md ===":
            current_file = "FUNCTION_EXPLANATIONS.md"
            continue

        elif clean_line == "=== SETUP_GUIDE.md ===":
            current_file = "SETUP_GUIDE.md"
            continue

        elif clean_line == "=== ARCHITECTURE_SUMMARY.md ===":
            current_file = "ARCHITECTURE_SUMMARY.md"
            continue

        elif clean_line == "=== CHANGELOG.md ===":
            current_file = "CHANGELOG.md"
            continue

        if current_file:
            docs[current_file] += line + "\n"

    for filename in docs:
        if not docs[filename].strip():
            docs[filename] = f"No content generated for {filename}."

    return docs


def generate_all_docs(files):
    code_context = prepare_code_context(files)
    analysis = analyze_project(files)
    analysis_text = format_analysis_for_prompt(analysis)

    prompt = f"""
You are an expert technical documentation generator.

Generate complete developer documentation for the given codebase.

IMPORTANT:
Return the answer in exactly these sections.
Use these section markers exactly:

=== README.md ===
content here

=== API_DOCS.md ===
content here

=== FUNCTION_EXPLANATIONS.md ===
content here

=== SETUP_GUIDE.md ===
content here

=== ARCHITECTURE_SUMMARY.md ===
content here

=== CHANGELOG.md ===
content here

Documentation requirements:

README.md:
- Project title
- Project overview
- Features
- Tech stack
- Folder structure
- Installation steps
- How to run
- Usage examples

API_DOCS.md:
- Detected API endpoints
- HTTP methods
- Purpose
- Request body if visible
- Response format if visible
- Example request
- If no APIs are found, clearly say so

FUNCTION_EXPLANATIONS.md:
- Important functions/classes
- File name
- Purpose
- Inputs
- Output
- Beginner-friendly explanation

SETUP_GUIDE.md:
- Prerequisites
- Installation commands
- Environment variables
- How to run locally
- Common setup errors

ARCHITECTURE_SUMMARY.md:
- High-level architecture
- Main modules/files
- Data flow
- How files connect
- Important dependencies

CHANGELOG.md:
- Current functionality summary
- Important modules
- Changed/important areas if detectable
- Documentation sections that may need updates

Project Analysis:
{analysis_text}

Codebase:
{code_context}
"""

    output = ask_ai(prompt)
    return split_generated_docs(output)