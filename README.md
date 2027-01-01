# CineSage

# Mood AI Agent

A Streamlit conversational web application built with **LangChain** and **Google Gemini** that lets users switch between distinct personality modes (**Angry**, **Funny**, and **Sad**) with safe API-key resolution, transient-error retries, and model fallback for Streamlit Community Cloud deployment.

## Features

* **Personality Modes:** Choose between **Angry Mode**, **Funny Mode**, and **Sad Mode**, each backed by a dedicated system prompt and chat avatar.
* **Session Controls:** Exit a conversation by typing `0`, reset the current mood and history, or switch back to mode selection.
* **Deployment-Safe Secrets Lookup:** Checks `os.getenv("GOOGLE_API_KEY")` first and falls back to `st.secrets` inside a `try/except` block so local runs without `secrets.toml` do not raise `StreamlitSecretNotFoundError`.
* **Retry & Fallback Resilience:** Guards startup if `GOOGLE_API_KEY` is missing (`st.error` + `st.stop()`) and retries transient errors (`503`, `429`, `UNAVAILABLE`, `RESOURCE_EXHAUSTED`, timeouts) across `MODEL_CANDIDATES` (`gemini-3.5-flash` and `gemini-3.5-flash-lite`).
* **Clean Chat State:** Keeps `SystemMessage` out of `st.session_state.messages` and appends `HumanMessage` / `AIMessage` only after a successful invocation.

## Project Structure

```text
CineSage/
├── app.py              # Main Streamlit Mood AI Agent application (or your configured entry script)
├── requirements.txt    # Python dependencies
└── README.md
```

## Tech Stack

- **UI:** Streamlit
- **Orchestration:** LangChain (`langchain-core`, `langchain-google-genai`)
- **LLM:** Google Gemini (`gemini-3.5-flash`, with `gemini-3.5-flash-lite` fallback)
- **Config:** `python-dotenv`, Streamlit Secrets

## Local Setup (Windows / PowerShell)

```powershell
git clone [https://github.com/Subhan-N07/CineSage.git](https://github.com/Subhan-N07/CineSage.git)
cd CineSage
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

# 1. Clone the repository
git clone https://github.com/Subhan-N07/CineSage.git
cd CineSage

# 2. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the Streamlit app (change app.py to UIchatbot.py if needed)
streamlit run app.py
