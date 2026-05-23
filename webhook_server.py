import os
import json
import threading
from datetime import datetime
from flask import Flask, request, jsonify

from github_reader import fetch_repo_files
from doc_generator import generate_all_docs

app = Flask(__name__)

LOG_FILE = "webhook_events.json"
GENERATED_DOCS_FOLDER = "generated_docs"


def load_events():
    if not os.path.exists(LOG_FILE):
        return []

    with open(LOG_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_event(event_data):
    events = load_events()
    events.insert(0, event_data)

    with open(LOG_FILE, "w", encoding="utf-8") as file:
        json.dump(events[:20], file, indent=4)


def save_generated_docs(docs):
    os.makedirs(GENERATED_DOCS_FOLDER, exist_ok=True)

    for filename, content in docs.items():
        file_path = os.path.join(GENERATED_DOCS_FOLDER, filename)

        with open(file_path, "w", encoding="utf-8") as file:
            file.write(content)


def extract_changed_files(payload):
    changed_files = []

    commits = payload.get("commits", [])

    for commit in commits:
        changed_files.extend(commit.get("added", []))
        changed_files.extend(commit.get("modified", []))
        changed_files.extend(commit.get("removed", []))

    return list(set(changed_files))


def process_github_event(repo_url, event_type, changed_files):
    try:
        save_event({
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "event": event_type,
            "repo": repo_url,
            "changed_files": changed_files,
            "status": "Processing started"
        })

        files = fetch_repo_files(repo_url)
        docs = generate_all_docs(files)
        save_generated_docs(docs)

        save_event({
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "event": event_type,
            "repo": repo_url,
            "changed_files": changed_files,
            "status": "Documentation updated successfully"
        })

    except Exception as error:
        save_event({
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "event": event_type,
            "repo": repo_url,
            "changed_files": changed_files,
            "status": f"Error: {str(error)}"
        })


@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "message": "DocPilot AI webhook server is running"
    })


@app.route("/github-webhook", methods=["POST"])
def github_webhook():
    event_type = request.headers.get("X-GitHub-Event")
    payload = request.json

    if not payload:
        return jsonify({"error": "No payload received"}), 400

    repo_info = payload.get("repository", {})
    repo_url = repo_info.get("html_url")

    if not repo_url:
        return jsonify({"error": "Repository URL not found"}), 400

    changed_files = extract_changed_files(payload)

    thread = threading.Thread(
        target=process_github_event,
        args=(repo_url, event_type, changed_files)
    )

    thread.start()

    return jsonify({
        "message": "Webhook received. Documentation update started.",
        "event": event_type,
        "repo": repo_url,
        "changed_files": changed_files
    }), 202


if __name__ == "__main__":
    app.run(port=5001, debug=True)