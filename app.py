import os
import tempfile
import streamlit as st

try:
    for key in ["GOOGLE_API_KEY", "SARVAM_API_KEY"]:
        if key in st.secrets:
            os.environ[key] = st.secrets[key]
except (FileNotFoundError, KeyError):
    pass

from main import run_pipeline
from core.rag_engine import ask_question

# debug 
import shutil
print("DENO PATH:", shutil.which("deno"), flush=True)
#----

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Video Intelligence",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

if "result" not in st.session_state:
    st.session_state.result = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "pending_question" not in st.session_state:
    st.session_state.pending_question = None


# --------------------------------------------------
# CUSTOM CSS
# --------------------------------------------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #f6f8fc;
    color: #172033;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 3rem;
}

/* Sidebar */

section[data-testid="stSidebar"] {
    background: #ffffff;
    border-right: 1px solid #e8edf5;
}

section[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
}

/* Headings */

h1, h2, h3 {
    color: #172033;
    letter-spacing: -0.5px;
}

/* Buttons */

.stButton > button,
.stFormSubmitButton > button {
    border-radius: 9px;
    border: 1px solid #dce4f0;
    font-weight: 600;
    transition: 0.2s ease;
}

.stButton > button:hover {
    border-color: #4778e8;
    color: #315fc5;
}

/* Primary button */

.stFormSubmitButton > button {
    background: #315fce;
    color: white;
    border: none;
    min-height: 45px;
}

.stFormSubmitButton > button:hover {
    background: #244eae;
    color: white;
}

/* Inputs */

.stTextInput input,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 9px;
}

/* Cards */

.info-card {
    background: #ffffff;
    border: 1px solid #e7ecf4;
    border-radius: 13px;
    padding: 20px;
    min-height: 115px;
}

.info-label {
    font-size: 12px;
    color: #78849a;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.7px;
}

.info-value {
    font-size: 25px;
    font-weight: 800;
    color: #172033;
    margin-top: 8px;
}

/* Main header */

.hero {
    background: #ffffff;
    border: 1px solid #e7ecf4;
    border-radius: 16px;
    padding: 30px;
    margin-bottom: 25px;
}

.hero-tag {
    color: #315fce;
    font-size: 12px;
    font-weight: 800;
    letter-spacing: 1.2px;
    text-transform: uppercase;
}

.hero-title {
    font-size: 34px;
    font-weight: 800;
    color: #172033;
    margin-top: 8px;
}

.hero-subtitle {
    color: #78849a;
    font-size: 15px;
    margin-top: 8px;
}

/* Section header */

.section-heading {
    font-size: 21px;
    font-weight: 700;
    margin: 24px 0 12px 0;
    color: #172033;
}

/* Tabs */

button[data-baseweb="tab"] {
    font-weight: 600;
}

/* Chat */

div[data-testid="stChatMessage"] {
    background: #ffffff;
    border: 1px solid #e7ecf4;
    border-radius: 12px;
    padding: 12px;
}

/* Download */

.stDownloadButton button {
    border-radius: 9px;
}

/* Divider */

hr {
    border-color: #e7ecf4;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

with st.sidebar:

    st.markdown("## 🎬 Video Intelligence")
    st.caption("AI-powered video analysis")

    st.divider()

    st.markdown("### Workspace")

    if st.button("＋  New analysis", use_container_width=True):
        st.session_state.result = None
        st.session_state.chat_history = []
        st.session_state.pending_question = None
        st.rerun()

    st.divider()

    st.markdown("### How it works")

    st.markdown("""
    1. Enter a YouTube URL or upload an audio/video file.
    2. Generate the transcript.
    3. Get an AI-powered summary.
    4. Extract important meeting insights.
    5. Ask questions about the video.
    """)

    st.divider()

    st.markdown("### Technologies")

    st.caption("Whisper / Sarvam")
    st.caption("Google Gemini")
    st.caption("LangChain")
    st.caption("ChromaDB")

    st.divider()

    if st.session_state.result:
        st.success("Analysis completed")
    else:
        st.info("Waiting for a video")


# --------------------------------------------------
# HERO SECTION
# --------------------------------------------------

st.markdown("""
<div class="hero">
    <div class="hero-tag">Your AI video workspace</div>
    <div class="hero-title">Understand videos. Faster.</div>
    <div class="hero-subtitle">
        Turn long videos and meetings into searchable knowledge,
        actionable insights, and clear summaries.
    </div>
</div>
""", unsafe_allow_html=True)



# --------------------------------------------------
# VIDEO INPUT
# --------------------------------------------------
st.markdown("### Start a new analysis")

with st.container(border=True):
    st.markdown("**Video or audio source**")

    source_type = st.radio(
        "Choose input method",
        ["YouTube URL", "Upload file"],
        horizontal=True
    )

    uploaded_file = None
    source = ""

    if source_type == "Upload file":
        uploaded_file = st.file_uploader(
            "Upload audio or video",
            type=[
                "mp3", "wav", "m4a", "mp4",
                "mpeg", "webm", "mov", "ogg", "flac"
            ]
        )

        if uploaded_file:
            st.success(f"Selected: {uploaded_file.name}")

    with st.form("video_form"):
        if source_type == "YouTube URL":
            source = st.text_input(
                "YouTube URL",
                placeholder="https://www.youtube.com/watch?v=..."
            )

        language = st.selectbox(
            "Transcription language",
            ["english", "hinglish"]
        )

        submitted = st.form_submit_button(
            "Analyse video  →",
            use_container_width=True
        )

    if submitted:
        if source_type == "YouTube URL" and not source.strip():
            st.warning("Please enter a YouTube URL.")

        elif source_type == "Upload file" and uploaded_file is None:
            st.warning("Please upload an audio or video file.")

        else:
            temp_path = None

            try:
                if source_type == "Upload file":
                    suffix = os.path.splitext(uploaded_file.name)[1]

                    with tempfile.NamedTemporaryFile(
                        delete=False,
                        suffix=suffix
                    ) as temp_file:
                        temp_file.write(uploaded_file.getbuffer())
                        temp_path = temp_file.name
                        source = temp_path

                with st.spinner(
                    "Processing your video... This may take a few minutes."
                ):
                    result = run_pipeline(
                        source.strip(),
                        language
                    )

                    st.session_state.result = result
                    st.session_state.chat_history = []
                    st.session_state.pending_question = None

                st.success("Your video analysis is ready!")
                st.rerun()

            except Exception as e:
                st.error(f"Something went wrong: {e}")

            finally:
                if temp_path and os.path.exists(temp_path):
                    os.remove(temp_path)        
# --------------------------------------------------
# ANALYSIS RESULTS
# --------------------------------------------------

result = st.session_state.result

if result:

    st.divider()

    st.markdown("## Analysis results")

    st.markdown(f"### {result['title']}")

    # Metrics

    transcript = result.get("transcript", "")
    word_count = len(transcript.split())

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(f"""
        <div class="info-card">
            <div class="info-label">Transcript words</div>
            <div class="info-value">{word_count:,}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        st.markdown(f"""
        <div class="info-card">
            <div class="info-label">Action items</div>
            <div class="info-value">✓</div>
        </div>
        """, unsafe_allow_html=True)

    with col3:
        st.markdown(f"""
        <div class="info-card">
            <div class="info-label">AI Q&A</div>
            <div class="info-value">Ready</div>
        </div>
        """, unsafe_allow_html=True)

    # Download transcript

    st.download_button(
        "↓ Download transcript",
        data=transcript,
        file_name="video_transcript.txt",
        mime="text/plain"
    )

    st.markdown("")

    # Result tabs

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "Summary",
        "Action Items",
        "Decisions",
        "Open Questions",
        "Transcript"
    ])

    with tab1:
        st.markdown("### Video summary")
        st.markdown(result["summary"])

    with tab2:
        st.markdown("### Action items")
        st.markdown(result["action_items"])

    with tab3:
        st.markdown("### Key decisions")
        st.markdown(result["key_decisions"])

    with tab4:
        st.markdown("### Unresolved questions")
        st.markdown(result["open_questions"])

    with tab5:
        st.markdown("### Full transcript")
        st.text_area(
            "Transcript",
            value=transcript,
            height=450,
            label_visibility="collapsed"
        )

    # --------------------------------------------------
    # CHAT SECTION
    # --------------------------------------------------

    st.divider()

    st.markdown("## 💬 Ask your video")

    st.caption(
        "Ask questions based on the content of your processed video."
    )

    # Suggested questions

    st.markdown("**Try asking**")

    suggestions = [
        "What are the main points?",
        "What are the important takeaways?",
        "Explain the most important discussion."
    ]

    suggestion_cols = st.columns(3)

    for i, suggestion in enumerate(suggestions):

        with suggestion_cols[i]:

            if st.button(
                suggestion,
                key=f"suggestion_{i}",
                use_container_width=True
            ):
                st.session_state.pending_question = suggestion

    # Display chat history

    for message in st.session_state.chat_history:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Chat input

    question = st.chat_input(
        "Ask anything about this video..."
    )

    # Suggested question takes priority

    if st.session_state.pending_question:

        question = st.session_state.pending_question
        st.session_state.pending_question = None

    if question:

        st.session_state.chat_history.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                try:
                    answer = ask_question(
                        result["rag_chain"],
                        question
                    )

                    st.markdown(answer)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                except Exception as e:
                    st.error(f"Unable to answer: {e}")

        st.rerun()

    if st.session_state.chat_history:

        if st.button("Clear chat history"):
            st.session_state.chat_history = []
            st.rerun()


# --------------------------------------------------
# EMPTY STATE
# --------------------------------------------------

else:

    st.markdown("")

    with st.container(border=True):

        st.markdown(
            "<div style='text-align:center; padding:35px 10px;'>"
            "<div style='font-size:45px;'>🎥</div>"
            "<h3>Ready to analyse your first video?</h3>"
            "<p style='color:#78849a;'>"
            "Your summaries, insights, transcripts, and AI chat "
            "will appear here after processing."
            "</p></div>",
            unsafe_allow_html=True
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.markdown(
    "<div style='text-align:center; color:#98a2b3; font-size:12px;'>"
    "VIDEO INTELLIGENCE · Powered by LangChain and Generative AI"
    "</div>",
    unsafe_allow_html=True
)
