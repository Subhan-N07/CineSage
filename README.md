# CineSage — Movie Info Extractor

A Streamlit web application built with **LangChain**, **Pydantic**, and **Google Gemini** that extracts structured movie metadata (`title`, `release_year`, `genre`, `director`, `cast`, `rating`, and `summary`) from unstructured paragraphs, with HTML-safe rendering, retry/fallback handling, and JSON/raw output inspection.

## Features

- **Structured Movie Extraction:** Uses `PydanticOutputParser` and a `Movie` schema to parse free-form paragraphs into typed fields.
- **Two Output Modes:** **Extract Movie Info** renders the styled card view; **Extract Data** also shows the structured JSON payload and raw model output.
- **Deployment-Safe Secrets Lookup:** Reads `GOOGLE_API_KEY` from environment variables (`.env`) first and falls back to `st.secrets` inside a `try/except` block so local runs without `secrets.toml` do not raise `StreamlitSecretNotFoundError`.
- **Retry & Fallback Resilience:** Stops cleanly with an error banner if `GOOGLE_API_KEY` is missing, handles both string and list-block model responses, and retries transient errors (`503`, `429`, `UNAVAILABLE`, `RESOURCE_EXHAUSTED`, `TIMEOUT`, `DEADLINE`) across `MODEL_CANDIDATES` (`gemini-3.8-flash` and `gemini-3.5-flash-lite`).
- **XSS-Safe Card Rendering:** Escapes extracted fields with `html.escape()` before injecting into the result card HTML.

## Tech Stack

- **UI:** Streamlit
- **Validation & Parsing:** Pydantic (`BaseModel`, `Field`), LangChain `PydanticOutputParser`
- **Orchestration:** LangChain (`langchain-core`, `langchain-google-genai`)
- **LLM:** Google Gemini (`gemini-3.8-flash`, with `gemini-3.5-flash-lite` fallback)
- **Config:** `python-dotenv`, Streamlit Secrets

## Project Structure

```text
CineSage/
├── app.py              # Entry script (update Streamlit Main file path if named differently)
├── requirements.txt    # Python dependencies
├── .gitignore
└── README.md
```

## Requirements

streamlit
python-dotenv
pydantic
langchain-core
langchain-google-genai

## local Setup

git clone [https://github.com/Subhan-N07/CineSage.git](https://github.com/Subhan-N07/CineSage.git)
cd CineSage
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

## Code Snippet

GOOGLE_API_KEY=your_gemini_api_key_here

## Run the app

streamlit run app.py
