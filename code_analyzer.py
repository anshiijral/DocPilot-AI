def analyze_project(files):
    """
    Analyzes code files using simple rules.

    It detects:
    - Functions
    - Classes
    - API routes
    - Dependencies
    """

    analysis = {
        "functions": [],
        "classes": [],
        "api_routes": [],
        "dependencies": [],
        "important_files": []
    }

    for path, content in files.items():
        analysis["important_files"].append(path)

        lines = content.splitlines()

        for line in lines:
            stripped = line.strip()

            if stripped.startswith("def "):
                analysis["functions"].append({
                    "file": path,
                    "name": stripped
                })

            elif stripped.startswith("class "):
                analysis["classes"].append({
                    "file": path,
                    "name": stripped
                })

            elif "@app.route" in stripped:
                analysis["api_routes"].append({
                    "file": path,
                    "route": stripped
                })

            elif "app.get(" in stripped:
                analysis["api_routes"].append({
                    "file": path,
                    "route": stripped
                })

            elif "app.post(" in stripped:
                analysis["api_routes"].append({
                    "file": path,
                    "route": stripped
                })

            elif "app.put(" in stripped:
                analysis["api_routes"].append({
                    "file": path,
                    "route": stripped
                })

            elif "app.delete(" in stripped:
                analysis["api_routes"].append({
                    "file": path,
                    "route": stripped
                })

        if path.endswith("requirements.txt"):
            analysis["dependencies"].append({
                "file": path,
                "type": "Python dependencies",
                "content": content
            })

        elif path.endswith("package.json"):
            analysis["dependencies"].append({
                "file": path,
                "type": "Node.js dependencies",
                "content": content
            })

    return analysis


def format_analysis_for_prompt(analysis):
    """
    Converts analysis dictionary into simple text
    that can be given to AI.
    """

    text = "PROJECT ANALYSIS\n\n"

    text += "Important Files:\n"
    for file in analysis["important_files"]:
        text += f"- {file}\n"

    text += "\nDetected Functions:\n"
    for func in analysis["functions"]:
        text += f"- {func['name']} in {func['file']}\n"

    text += "\nDetected Classes:\n"
    for cls in analysis["classes"]:
        text += f"- {cls['name']} in {cls['file']}\n"

    text += "\nDetected API Routes:\n"
    for route in analysis["api_routes"]:
        text += f"- {route['route']} in {route['file']}\n"

    text += "\nDetected Dependencies:\n"
    for dep in analysis["dependencies"]:
        text += f"- {dep['type']} found in {dep['file']}\n"

    return text