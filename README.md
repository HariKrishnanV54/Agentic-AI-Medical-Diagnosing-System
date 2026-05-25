# Doctor Assistant System

A web-based assistant for patients and doctors to analyze symptoms, lab reports and scan results, generate medication suggestions, and manage doctor approvals.

## Features

- **Chat with Assistant:** Patients can chat and describe their symptoms.
- **Lab Report Analyzer:** Upload lab reports as images for AI-powered analysis.
- **Scan Result Analyzer:** Upload scan results as images for AI-powered analysis.
- **Doctor Review:** Doctors see pending analysis requests, review both lab and scan findings, and approve or reject medication suggestions.
- **Medication Suggestions:** Medication suggestions are generated in HTML format for clarity and shown to the user after doctor approval.
- **Rejection Handling:** If a medication is rejected by the doctor, the user is notified with a clear message.

## Project Structure (module-wise)

```
├── app.py                 # Entry point; mounts routers and CORS
├── config.py              # Settings from env (OPENAI_API_KEY, DATA_DIR, etc.)
├── core/                   # Infrastructure
│   ├── llm.py             # LLM client (LangChain/OpenAI)
│   ├── websocket.py        # WebSocket connection manager
│   └── logging_config.py  # Logging setup
├── agents/                 # LLM-based agents
│   ├── symptom_analyzer.py # Symptom chat → test/scan recommendations
│   ├── lab_report_analyzer.py
│   ├── scan_result_analyzer.py
│   ├── diagnostic.py      # Diagnostic summary for doctor
│   ├── medication_suggestion.py
│   └── vision.py          # Image → text (OpenAI Vision)
├── services/               # Business logic & storage
│   ├── storage.py         # JSON file read/write (conversations, reports, medication)
│   └── reports.py         # Pending reports aggregation by user
├── api/routes/             # FastAPI routes
│   ├── pages.py           # /, /doctor, /my_medication
│   ├── websocket.py       # /ws
│   ├── reports.py         # /analyze_lab_report, /analyze_scan_result
│   └── doctor.py          # /doctor/review, /doctor/medication_action
└── templates/             # HTML (index, doctor, doctor_review, my_medication)
```

## Running the App

1. **Install dependencies**  
   (Python 3.10+ recommended.)

   ```bash
   pip install -r requirements.txt
   ```

2. **Configure environment**  
   Copy `.env.example` to `.env` and set `OPENAI_API_KEY`. Optional: `DATA_DIR`, `CORS_ORIGINS`, `LOG_LEVEL`.

3. **Start the server**

   ```bash
   uvicorn app:app --reload --port 8000
   ```

4. **Open your browser**  
   Visit [http://localhost:8000](http://localhost:8000)
