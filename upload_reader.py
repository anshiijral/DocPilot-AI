def read_uploaded_files(uploaded_files):
    """
    Reads files uploaded by user through Streamlit.
    """

    files = {}

    for uploaded_file in uploaded_files:
        try:
            content = uploaded_file.read().decode("utf-8", errors="ignore")
            files[uploaded_file.name] = content[:6000]

        except Exception:
            files[uploaded_file.name] = "Could not read this file."

    return files