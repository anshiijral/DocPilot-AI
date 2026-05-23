import hashlib


def calculate_file_hash(content):
    """
    Converts file content into a unique hash.
    If the file changes, the hash changes.
    """
    return hashlib.md5(content.encode("utf-8")).hexdigest()


def create_snapshot(files):
    """
    Creates a snapshot of current files.
    """
    snapshot = {}

    for path, content in files.items():
        snapshot[path] = calculate_file_hash(content)

    return snapshot


def detect_changed_files(old_snapshot, new_snapshot):
    """
    Compares old and new snapshots.
    """
    added_files = []
    modified_files = []
    deleted_files = []

    old_files = set(old_snapshot.keys())
    new_files = set(new_snapshot.keys())

    for file in new_files - old_files:
        added_files.append(file)

    for file in old_files - new_files:
        deleted_files.append(file)

    for file in old_files.intersection(new_files):
        if old_snapshot[file] != new_snapshot[file]:
            modified_files.append(file)

    return {
        "added": added_files,
        "modified": modified_files,
        "deleted": deleted_files
    }


def decide_docs_to_update(changed_files):
    """
    Decides which documentation should be updated
    based on changed files.
    """
    docs_to_update = set()

    all_changed = (
        changed_files["added"]
        + changed_files["modified"]
        + changed_files["deleted"]
    )

    for file in all_changed:
        lower_file = file.lower()

        if any(keyword in lower_file for keyword in ["route", "api", "controller"]):
            docs_to_update.add("API_DOCS.md")
            docs_to_update.add("FUNCTION_EXPLANATIONS.md")

        if any(keyword in lower_file for keyword in ["main", "app", "server"]):
            docs_to_update.add("README.md")
            docs_to_update.add("ARCHITECTURE_SUMMARY.md")
            docs_to_update.add("API_DOCS.md")

        if any(keyword in lower_file for keyword in ["requirements", "package.json", "dockerfile"]):
            docs_to_update.add("SETUP_GUIDE.md")
            docs_to_update.add("ARCHITECTURE_SUMMARY.md")

        if lower_file.endswith(".py") or lower_file.endswith(".js") or lower_file.endswith(".ts"):
            docs_to_update.add("FUNCTION_EXPLANATIONS.md")

    docs_to_update.add("CHANGELOG.md")

    return list(docs_to_update)