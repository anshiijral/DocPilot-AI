from code_analyzer import analyze_project
from change_detector import create_snapshot, detect_changed_files, decide_docs_to_update

files_v1 = {
    "app.py": """
from flask import Flask

app = Flask(__name__)

@app.route("/todos", methods=["GET"])
def get_todos():
    return {"todos": []}
""",
    "requirements.txt": "flask"
}

files_v2 = {
    "app.py": """
from flask import Flask

app = Flask(__name__)

@app.route("/todos", methods=["GET"])
def get_todos():
    return {"todos": []}

@app.route("/todos", methods=["POST"])
def add_todo():
    return {"message": "Todo added"}
""",
    "requirements.txt": "flask"
}

analysis = analyze_project(files_v1)
print("ANALYSIS:")
print(analysis)

old_snapshot = create_snapshot(files_v1)
new_snapshot = create_snapshot(files_v2)

changes = detect_changed_files(old_snapshot, new_snapshot)
print("\nCHANGES:")
print(changes)

docs_to_update = decide_docs_to_update(changes)
print("\nDOCS TO UPDATE:")
print(docs_to_update)