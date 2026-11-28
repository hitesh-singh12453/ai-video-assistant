# 🎬 AI Video Assistant

An AI-powered application that transforms long videos and audio recordings into searchable knowledge. It automatically generates transcripts, summaries, action items, key decisions, and open questions — and lets users ask questions about the content using Retrieval-Augmented Generation (RAG).

## 🚀 Features

- **Video & Audio Processing:** Process YouTube videos and local audio/video files.
- **Speech-to-Text:** Generate transcripts using OpenAI Whisper or Sarvam AI.
- **AI Summarization:** Generate concise summaries of long recordings.
- **Action Item Extraction:** Identify tasks, responsible owners, and deadlines.
- **Key Decision Extraction:** Extract important decisions from conversations.
- **Open Question Extraction:** Identify unresolved questions and follow-up topics.
- **RAG-based Question Answering:** Ask questions about the processed video and receive context-aware answers.
- **Interactive Web Interface:** Use a Streamlit interface to process videos, explore results, and chat with the AI assistant.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Web interface |
| LangChain | LLM application orchestration |
| Google Gemini | Summarization and information extraction |
| OpenAI Whisper | Speech transcription |
| Sarvam AI | Speech transcription |
| Hugging Face Embeddings | Text embeddings |
| ChromaDB | Vector database |
| FFmpeg | Audio processing |
| yt-dlp | YouTube audio downloading |

## 🏗️ Project Architecture

```text
AI-Video-Assistant/
│
├── app.py
├── main.py
│
├── core/
│   ├── transcriber.py
│   ├── summarizer.py
│   ├── extractor.py
│   └── rag_engine.py
│
├── utils/
│   └── audio_processor.py
│
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## ⚙️ How It Works

1. **Input:** User provides a YouTube URL or local audio/video file path.
2. **Audio Processing:** Audio is downloaded or extracted and divided into manageable chunks.
3. **Transcription:** Audio chunks are converted into text using Whisper or Sarvam AI.
4. **Information Extraction:** Gemini generates a title, summary, action items, key decisions, and open questions.
5. **Vector Embeddings:** Transcript content is converted into embeddings.
6. **Vector Storage:** Chunks and embeddings are stored in ChromaDB.
7. **Question Answering:** The RAG pipeline retrieves relevant transcript content and generates answers to user questions.

## 💻 Installation & Setup

### 1. Clone the repository

```bash
git git clone https://github.com/hitesh-singh12453/ai-video-assistant.git
cd ai-video-assistant
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the root directory:

```env
GOOGLE_API_KEY=your_google_api_key
SARVAM_API_KEY=your_sarvam_api_key
```

Add any other API keys required by your selected services.

**Important:** Never upload your `.env` file or expose API keys on GitHub.

### 5. Install FFmpeg

FFmpeg is required for audio processing.

Download it from:

https://ffmpeg.org/download.html

Ensure FFmpeg is added to your system PATH.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 📌 Example Use Cases

- Summarizing long educational YouTube videos.
- Extracting action items from business meetings.
- Identifying important decisions from discussions.
- Finding specific information inside lengthy recordings.
- Asking questions about video content without watching the entire video again.

## 🔮 Future Improvements

- Support for multiple video uploads.
- Better transcript chunking for long recordings.
- Persistent storage of processed video sessions.
- Export summaries and insights as PDF.
- Improved conversational memory.
- Cloud deployment and public access.

## 👨‍💻 Author

**Hitesh Singh**

A Generative AI project exploring speech processing, LLM-based information extraction, vector databases, and Retrieval-Augmented Generation.

---

⭐ If you find this project useful, consider giving it a star!