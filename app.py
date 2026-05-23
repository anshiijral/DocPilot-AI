import os
import streamlit as st
from github_reader import fetch_repo_files
from upload_reader import read_uploaded_files
from doc_generator import generate_all_docs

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

.main {
    background-color: #0e1117;
    color: white;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    padding-left: 3rem;
    padding-right: 3rem;
}

h1, h2, h3 {
    color: white;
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
}

.metric-card {
    background-color: #161b22;
    padding: 20px;
    border-radius: 12px;
    border: 1px solid #30363d;
    text-align: center;
}

.feature-card {
    background-color: #161b22;
    padding: 18px;
    border-radius: 12px;
    border: 1px solid #30363d;
    height: 150px;
}

.code-box {
    background-color: #161b22;
    padding: 15px;
    border-radius: 10px;
    border: 1px solid #30363d;
}

</style>
""", unsafe_allow_html=True)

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
    """)

    st.divider()

    st.caption("Hackathon Build")

# -----------------------------
# HEADER
# -----------------------------

st.title("DocPilot AI")
st.subheader("Code changes. Documentation follows.")

st.write(
    """
    Generate clean technical documentation from GitHub repositories
    or uploaded source code files using AI.
    """
)

# -----------------------------
# FEATURE CARDS
# -----------------------------

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("""
    <div class="feature-card">
        <h4>Repository Analysis</h4>
        <p>Analyze entire GitHub repositories and extract code structure automatically.</p>
    </div>
    """, unsafe_allow_html=True)

with col2:
    st.markdown("""
    <div class="feature-card">
        <h4>AI Documentation</h4>
        <p>Generate README files, API references, setup guides, and summaries.</p>
    </div>
    """, unsafe_allow_html=True)

with col3:
    st.markdown("""
    <div class="feature-card">
        <h4>Export Support</h4>
        <p>Download generated markdown documentation instantly.</p>
    </div>
    """, unsafe_allow_html=True)

st.divider()

# -----------------------------
# INPUT SECTION
# -----------------------------

input_method = st.radio(
    "Select Input Method",
    ["GitHub Repository Link", "Upload Code Files"]
)

files = {}

# -----------------------------
# GITHUB MODE
# -----------------------------

if input_method == "GitHub Repository Link":

    repo_url = st.text_input(
        "GitHub Repository URL",
        placeholder="https://github.com/username/repository"
    )

    if st.button("Generate Documentation"):

        if not repo_url:
            st.error("Please enter a valid GitHub repository URL.")

        else:

            with st.spinner("Reading repository files..."):
                files = fetch_repo_files(repo_url)

            if not files:
                st.error("No readable source files detected.")

            else:

                st.success(f"Successfully analyzed {len(files)} files.")

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Files Read", len(files))

                with col2:
                    st.metric("Documentation Status", "Generated")

                with col3:
                    st.metric("Output Files", 5)

                st.subheader("Detected Files")

                st.code("\n".join(files.keys()))

                with st.spinner("Generating documentation using AI..."):
                    docs = generate_all_docs(files)

                os.makedirs("generated_docs", exist_ok=True)

                # -----------------------------
                # TABS
                # -----------------------------

                tab1, tab2, tab3, tab4, tab5 = st.tabs([
                    "README",
                    "API Docs",
                    "Functions",
                    "Setup Guide",
                    "Architecture"
                ])

                tab_mapping = [
                    ("README.md", tab1),
                    ("API_DOCS.md", tab2),
                    ("FUNCTIONS.md", tab3),
                    ("SETUP_GUIDE.md", tab4),
                    ("ARCHITECTURE.md", tab5)
                ]

                for filename, tab in tab_mapping:

                    content = docs.get(filename, "No content generated.")

                    with open(
                        f"generated_docs/{filename}",
                        "w",
                        encoding="utf-8"
                    ) as f:
                        f.write(content)

                    with tab:
                        st.markdown(content)

                        st.download_button(
                            label=f"Download {filename}",
                            data=content,
                            file_name=filename,
                            mime="text/markdown"
                        )

# -----------------------------
# UPLOAD MODE
# -----------------------------

elif input_method == "Upload Code Files":

    uploaded_files = st.file_uploader(
        "Upload Source Code Files",
        accept_multiple_files=True
    )

    if st.button("Generate Documentation"):

        if not uploaded_files:
            st.error("Please upload at least one source code file.")

        else:

            with st.spinner("Reading uploaded files..."):
                files = read_uploaded_files(uploaded_files)

            st.success(f"Successfully analyzed {len(files)} uploaded files.")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Files Read", len(files))

            with col2:
                st.metric("Documentation Status", "Generated")

            with col3:
                st.metric("Output Files", 5)

            st.subheader("Uploaded Files")

            st.code("\n".join(files.keys()))

            with st.spinner("Generating documentation using AI..."):
                docs = generate_all_docs(files)

            os.makedirs("generated_docs", exist_ok=True)

            tab1, tab2, tab3, tab4, tab5 = st.tabs([
                "README",
                "API Docs",
                "Functions",
                "Setup Guide",
                "Architecture"
            ])

            tab_mapping = [
                ("README.md", tab1),
                ("API_DOCS.md", tab2),
                ("FUNCTIONS.md", tab3),
                ("SETUP_GUIDE.md", tab4),
                ("ARCHITECTURE.md", tab5)
            ]

            for filename, tab in tab_mapping:

                content = docs.get(filename, "No content generated.")

                with open(
                    f"generated_docs/{filename}",
                    "w",
                    encoding="utf-8"
                ) as f:
                    f.write(content)

                with tab:
                    st.markdown(content)

                    st.download_button(
                        label=f"Download {filename}",
                        data=content,
                        file_name=filename,
                        mime="text/markdown"
                    )

# -----------------------------
# FOOTER
# -----------------------------

st.divider()

st.caption(
    "DocPilot AI • AI-Powered Developer Documentation Assistant"
)