multilingual-ai-assistant/
├── frontend/                       # React (Vite)
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.jsx
│       ├── App.jsx
│       ├── api/                    # fetch wrappers
│       │   ├── client.js           # base URL, auth header
│       │   ├── auth.js             # register, login
│       │   ├── upload.js           # chunked upload + status polling
│       │   └── ask.js              # text/mic questions, streaming
│       ├── components/
│       │   ├── UploadPanel.jsx
│       │   ├── FileStatus.jsx
│       │   ├── ChatWindow.jsx
│       │   ├── MicButton.jsx
│       │   ├── LanguageSelector.jsx
│       │   └── QuotaBadge.jsx      # "3 of 5 questions left today"
│       ├── hooks/
│       │   ├── useAuth.js
│       │   └── useRecorder.js      # MediaRecorder
│       └── pages/
│           ├── Login.jsx
│           ├── Register.jsx
│           └── Dashboard.jsx
│
├── backend/                        # FastAPI (web layer only)
│   ├── __init__.py
│   ├── app.py                      # create app, CORS, include routers
│   ├── config.py                   # settings from .env
│   ├── database.py                 # engine, session
│   ├── models.py                   # User, Document, QuestionLog
│   ├── schemas.py                  # request/response models
│   ├── security.py                 # password hashing, JWT
│   ├── deps.py                     # get_current_user, get_db
│   ├── quota.py                    # 5 questions/day check + increment
│   └── routes/
│       ├── __init__.py
│       ├── auth.py                 # /register, /login
│       ├── upload.py               # /upload/chunk, /status/{id}
│       └── ask.py                  # /summary, /ask, /tts
│
├── src/                            # AI logic, no web code
│   ├── __init__.py
│   ├── main/
│   │   ├── __init__.py
│   │   ├── speech_to_text.py       # Whisper: detect language + transcribe
│   │   ├── text_to_speech.py       # MMS-TTS (VitsModel, VitsTokenizer)
│   │   ├── ocr.py                  # Tesseract for PDF and images
│   │   ├── video_processor.py      # ffmpeg audio extraction + transcribe
│   │   ├── loader.py               # any file type -> text documents
│   │   ├── chunker.py              # text splitting
│   │   ├── embeddings.py           # bge-m3
│   │   ├── vector_store.py         # ChromaDB
│   │   ├── retriever.py            # search (+ optional rerank)
│   │   ├── llm.py                  # Gemini / Hugging Face wrapper
│   │   ├── summarizer.py           # summary in the document's language
│   │   └── rag_pipeline.py         # ties it all together
│   └── utils/
│       ├── __init__.py
│       ├── language.py             # detect language, Whisper -> MMS code map
│       ├── audio.py                # ffmpeg helpers, format conversion
│       ├── file_utils.py           # save/merge chunks, file types, cleanup
│       ├── logger.py
│       └── constants.py            # DAILY_LIMIT = 5, chunk sizes, paths
│
├── data/                           # created at runtime, gitignored
│   ├── uploads/
│   ├── chroma_db/
│   └── tts_output/
│
├── .env                            # API keys, JWT secret, DB URL
├── .gitignore
├── requirements.txt
└── README.md