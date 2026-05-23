import os
import streamlit as st

from github_reader import fetch_repo_files
from upload_reader import read_uploaded_files

st.set_page_config(
    page_title="DocPilot AI",
    page_icon="📘",
    layout="wide"
)

# -----------------------------
# CUSTOM CSS
# -----------------------------

st.markdown("""
<style>
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    padding-left: 3rem;
    padding-right: 3rem;
}

.stButton>button {
    width: 100%;
    border-radius: 10px;
    height: 3em;
    background-color: #2563eb;
    color: white;
    border: none;
    font-weight: 600;
}

.stButton>button:hover {
    background-color: #1d4ed8;
    color: white;
}

.feature-card {
    background-color: #161b22;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #30363d;
    min-height: 150px;
}

.feature-card h4 {
    color: white;
}

.feature-card p {
    color: #c9d1d9;
}

.small-note {
    color: #8b949e;
    font-size: 14px;
}
</style>
""", unsafe_allow_html=True)


# -----------------------------
# HELPER FUNCTIONS
# -----------------------------

def calculate_doc_score(docs):
    expected_docs = [
        "README.md",
        "API_DOCS.md",
        "FUNCTION_EXPLANATIONS.md",
        "SETUP_GUIDE.md",
        "ARCHITECTURE_SUMMARY.md",
        "CHANGELOG.md"
    ]

    score = 0

    for doc_name in expected_docs:
        if doc_name in docs and docs[doc_name].strip():
            score += 100 // len(expected_docs)

    return min(score, 100)


def save_generated_docs(docs):
    os.makedirs("generated_docs", exist_ok=True)

    for filename, content in docs.items():
        file_path = os.path.join("generated_docs", filename)

        with open(file_path, "w", encoding="utf-8") as file:
            file.write(content)


def display_detected_files(files):
    st.subheader("Detected Files")

    with st.expander("View files sent to AI"):
        st.code("\n".join(files.keys()))


def display_docs(docs):
    st.success("Documentation generated successfully!")

    score = calculate_doc_score(docs)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Documentation Health Score", f"{score}/100")

    with col2:
        st.metric("Documentation Status", "Generated")

    with col3:
        st.metric("Output Files", len(docs))

    if score >= 80:
        st.success("Great documentation coverage!")
    elif score >= 50:
        st.warning("Documentation is partially complete.")
    else:
        st.error("Documentation needs improvement.")

    st.divider()

    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "README",
        "API Docs",
        "Functions",
        "Setup Guide",
        "Architecture",
        "Changelog"
    ])

    tab_mapping = [
        ("README.md", tab1),
        ("API_DOCS.md", tab2),
        ("FUNCTION_EXPLANATIONS.md", tab3),
        ("SETUP_GUIDE.md", tab4),
        ("ARCHITECTURE_SUMMARY.md", tab5),
        ("CHANGELOG.md", tab6)
    ]

    for filename, tab in tab_mapping:
        content = docs.get(filename, "No content generated for this section.")

        with tab:
            st.markdown(content)

            st.download_button(
                label=f"Download {filename}",
                data=content,
                file_name=filename,
                mime="text/markdown",
                key=f"download_{filename}"
            )

    st.divider()

    st.subheader("Download All Generated Files")

    for filename, content in docs.items():
        st.download_button(
            label=f"Download {filename}",
            data=content,
            file_name=filename,
            mime="text/markdown",
            key=f"download_all_{filename}"
        )


def generate_documentation(files):
    try:
        from doc_generator import generate_all_docs
    except Exception as error:
        st.error(f"Could not load AI documentation generator: {error}")
        return None

    try:
        with st.spinner("Generating documentation using Gemini AI..."):
            docs = generate_all_docs(files)

        save_generated_docs(docs)
        return docs

    except Exception as error:
        st.error(f"Error generating documentation: {error}")
        return None


# -----------------------------
# SIDEBAR
# -----------------------------

with st.sidebar:
    st.title("DocPilot AI")

    st.markdown("""
    AI-powered technical documentation generator.

    Automatically generate:
    - README files
    - API documentation
    - Function explanations
    - Setup guides
    - Architecture summaries
    - Changelogs
    """)

    st.divider()

    input_method = st.radio(
        "Select Input Method",
        ["GitHub Repository Link", "Upload Code Files"]
    )

    repo_url = ""
    uploaded_files = None

    if input_method == "GitHub Repository Link":
        repo_url = st.text_input(
            "GitHub Repository URL",
            placeholder="https://github.com/username/repository"
        )

    elif input_method == "Upload Code Files":
        uploaded_files = st.file_uploader(
            "Upload Source Code Files",
            accept_multiple_files=True
        )

    st.divider()

    generate_button = st.button("Generate Documentation")

    st.caption("Hackathon Build")


# -----------------------------
# HEADER
# -----------------------------

st.title("DocPilot AI")
st.subheader("Code changes. Documentation follows.")

st.write(
    "Generate clean technical documentation from GitHub repositories "
    "or uploaded source code files using AI."
)

st.divider()


# -----------------------------
# FEATURE CARDS
# -----------------------------

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-card">
        <h4>Repository Analysis</h4>
        <p>Analyze GitHub repositories and extract useful code structure automatically.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <h4>AI Documentation</h4>
        <p>Generate README, API references, setup guides, function explanations, and architecture docs.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
        <h4>Export Support</h4>
        <p>Download generated Markdown documentation instantly.</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()


# -----------------------------
# MAIN LOGIC
# -----------------------------

if generate_button:
    files = {}

    if input_method == "GitHub Repository Link":
        if not repo_url.strip():
            st.error("Please enter a valid GitHub repository URL.")
        else:
            try:
                with st.spinner("Reading GitHub repository files..."):
                    files = fetch_repo_files(repo_url.strip())

            except Exception as error:
                st.error(f"Error reading GitHub repository: {error}")

    elif input_method == "Upload Code Files":
        if not uploaded_files:
            st.error("Please upload at least one source code file.")
        else:
            try:
                with st.spinner("Reading uploaded files..."):
                    files = read_uploaded_files(uploaded_files)

            except Exception as error:
                st.error(f"Error reading uploaded files: {error}")

    if files:
        st.success(f"Successfully analyzed {len(files)} files.")

        display_detected_files(files)

        docs = generate_documentation(files)

        if docs:
            display_docs(docs)


# -----------------------------
# FOOTER
# -----------------------------

st.divider()

st.caption("DocPilot AI • AI-Powered Developer Documentation Assistant")
# webhook test