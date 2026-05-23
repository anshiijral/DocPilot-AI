def read_uploaded_files(uploaded_files):
    files = {}

    for file in uploaded_files:
        files[file.name] = file.read().decode("utf-8")

    return files