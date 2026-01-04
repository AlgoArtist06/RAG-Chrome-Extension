# Llama RAG - YouTube Chat

A powerful Chrome Extension that allows you to chat with any YouTube video in real-time. Usage of **Llama-3.3-70B** via separate RAG pipeline ensures high-quality, context-aware answers based on the video's transcript.

## 🚀 Features

- **YouTube Transcript Integration**: Automatically fetches and processes video transcripts (English & Hindi support).
- **RAG Architecture**: Uses Retrieval-Augmented Generation to answer questions strictly from the video content.
- **Smart Query Rewriting**: Translates Hindi queries to English and optimizes them for semantic search.
- **Vector Search**: Utilizes FAISS for efficient similarity search within video segments.
- **Chrome Extension UI**: Clean and simple popup interface to interact with the backend while watching videos.

## 🛠 Tech Stack

- **Backend**: FastAPI, LangChain, HuggingFace Hub, FAISS, YouTube Transcript API
- **Frontend**: HTML, CSS, Vanilla JavaScript (Chrome Extension)
- **Model**: meta-llama/Llama-3.3-70B-Instruct (via HuggingFace Inference API)
- **Embeddings**: BAAI/bge-large-en-v1.5

## 📦 Installation & Setup

### 1. Backend Setup

Navigate to the backend directory and install dependencies:

```bash
cd backend
pip install -r requirements.txt
```

Run the FastAPI server:

```bash
python main.py
```

The server will start at `http://localhost:8000`.

> **Note**: The application uses a HuggingFace API Token. By default, a demo token is hardcoded in `main.py`. For production, it's recommended to set the `HUGGINGFACEHUB_API_TOKEN` environment variable.

### 2. Chrome Extension Setup

1. Open Google Chrome and navigate to `chrome://extensions/`.
2. Enable **Developer mode** in the top right corner.
3. Click **Load unpacked**.
4. Select the `extension` folder from this repository.
5. The "Llama RAG - YouTube Chat" extension should now appear in your browser.

## 💡 Usage

1. **Start the Backend**: Ensure the Python server is running (`python main.py`).
2. **Open YouTube**: Go to any YouTube video you want to chat with.
3. **Open Extension**: Click the extension icon.
4. **Initialize**: Click the "Initialize Video" button. This will fetch the transcript and index it.
5. **Chat**: Type your question in the input box and hit Send. The AI will answer based on the video content!

## 📂 Project Structure

```
├── backend/
│   ├── main.py              # FastAPI server & RAG logic
│   └── requirements.txt     # Python dependencies
├── extension/
│   ├── manifest.json        # Extension configuration
│   ├── popup.html           # Popup UI
│   ├── popup.css            # Styles
│   └── popup.js             # Frontend logic
└── README.md                # Project documentation
```

## ⚠️ Requirements

- Python 3.8+
- Active Internet connection (for HuggingFace API & YouTube transcripts)

## 📄 License

This project is open-source and available for educational purposes.
