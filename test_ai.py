from doc_generator import generate_readme

files = {
    "app.py": """
from flask import Flask

app = Flask(__name__)

@app.route("/hello", methods=["GET"])
def hello():
    return {"message": "Hello World"}
""",
    "requirements.txt": "flask"
}

readme = generate_readme(files)

print(readme)