import html
import os
import time
from typing import List, Optional

import streamlit as st
from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field

load_dotenv()

MODEL_CANDIDATES = [
    "gemini-3.8-flash",
    "gemini-3.5-flash-lite",
    "gemini-3.4-flash",
    "gemini-3.6-flash",
    "gemini-3.5-flash",
]

TRANSIENT_TOKENS = (
    "503",
    "UNAVAILABLE",
    "429",
    "RESOURCE_EXHAUSTED",
    "TIMEOUT",
    "DEADLINE",
)


def get_api_key(name: str = "GOOGLE_API_KEY") -> Optional[str]:
    value = os.getenv(name)
    if value:
        return value
    try:
        return st.secrets.get(name)
    except Exception:
        return None


def extract_text_content(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            part.get("text", "") if isinstance(part, dict) else str(part)
            for part in content
        )
    return str(content)


class Movie(BaseModel):
    title: str = Field(description="Movie title")
    release_year: Optional[int] = Field(default=None, description="Release year")
    genre: List[str] = Field(default_factory=list, description="List of genres")
    director: Optional[str] = Field(default=None, description="Director name")
    cast: List[str] = Field(default_factory=list, description="Main cast members")
    rating: Optional[float] = Field(default=None, description="Rating score")
    summary: str = Field(description="Short summary of the movie")


@st.cache_resource
def get_prompt_and_parser():
    parser = PydanticOutputParser(pydantic_object=Movie)
    prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            "Extract movie information from the paragraph.\n{format_instructions}",
        ),
        ("human", "{paragraph}"),
    ]).partial(format_instructions=parser.get_format_instructions())
    return prompt, parser


def invoke_with_retry(formatted_prompt, api_key: str) -> str:
    last_err = None
    for model_name in MODEL_CANDIDATES:
        model = ChatGoogleGenerativeAI(
            model=model_name,
            api_key=api_key,
            max_retries=2,
            timeout=45,
        )
        for attempt in range(2):
            try:
                raw_response = model.invoke(formatted_prompt)
                return extract_text_content(raw_response.content)
            except Exception as exc:
                last_err = exc
                msg = str(exc).upper()
                if not any(token in msg for token in TRANSIENT_TOKENS):
                    raise
                time.sleep(1.2 * (attempt + 1))
    raise last_err


def render_movie_card(movie_data: Movie):
    genres_html = (
        "".join(
            f"<span class='badge'>{html.escape(g)}</span>"
            for g in movie_data.genre
        )
        if movie_data.genre
        else "—"
    )
    cast_html = (
        "".join(
            f"<span class='badge'>{html.escape(c)}</span>"
            for c in movie_data.cast
        )
        if movie_data.cast
        else "—"
    )
    title_text = html.escape(movie_data.title)
    release_year_text = (
        html.escape(str(movie_data.release_year))
        if movie_data.release_year is not None
        else "—"
    )
    director_text = (
        html.escape(movie_data.director) if movie_data.director else "—"
    )
    rating_text = (
        html.escape(str(movie_data.rating))
        if movie_data.rating is not None
        else "—"
    )
    summary_text = html.escape(movie_data.summary)

    st.markdown(
        f"""
        <div class="result-card">
            <div class="field-label">Title</div>
            <div class="field-value"><strong>{title_text}</strong></div>
            <div class="field-label">Release Year</div>
            <div class="field-value">{release_year_text}</div>
            <div class="field-label">Director</div>
            <div class="field-value">{director_text}</div>
            <div class="field-label">Rating</div>
            <div class="field-value">{rating_text}</div>
            <div class="field-label">Genre</div>
            <div class="field-value">{genres_html}</div>
            <div class="field-label">Cast</div>
            <div class="field-value">{cast_html}</div>
            <div class="field-label">Summary</div>
            <div class="field-value" style="margin-bottom: 0;">{summary_text}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.set_page_config(
    page_title="Movie Info Extractor",
    page_icon="🎬",
    layout="centered",
)

st.markdown(
    """
    <style>
        .main-header {
            background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
            padding: 1.5rem 1.75rem;
            border-radius: 14px;
            border: 1px solid #334155;
            margin-bottom: 1.25rem;
        }
        .main-header h1 {
            margin: 0;
            font-size: 1.75rem;
            color: #f8fafc;
        }
        .main-header p {
            margin: 0.35rem 0 0 0;
            color: #94a3b8;
            font-size: 0.95rem;
        }
        .result-card {
            background-color: #1e293b;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 1.25rem;
            margin-top: 1rem;
        }
        .field-label {
            color: #94a3b8;
            font-size: 0.8rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-bottom: 0.25rem;
        }
        .field-value {
            color: #f8fafc;
            font-size: 1rem;
            margin-bottom: 0.9rem;
        }
        .badge {
            display: inline-block;
            background-color: #0f172a;
            color: #38bdf8;
            border: 1px solid #1e3a5f;
            padding: 0.2rem 0.6rem;
            border-radius: 999px;
            font-size: 0.85rem;
            margin-right: 0.35rem;
            margin-bottom: 0.35rem;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

api_key = get_api_key("GOOGLE_API_KEY")
if api_key:
    os.environ["GOOGLE_API_KEY"] = api_key
else:
    st.error(
        "Missing `GOOGLE_API_KEY`. Add it to `.env` locally or to **Settings → Secrets** on Streamlit Community Cloud."
    )
    st.stop()

st.markdown(
    """
    <div class="main-header">
        <h1>🎬 Movie Info Extractor</h1>
        <p>Paste a movie paragraph to extract structured details using LangChain and Gemini.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

para = st.text_area(
    "Give your paragraph",
    height=170,
    placeholder="Enter a paragraph describing a movie...",
)

col1, col2 = st.columns(2)
extract_movie_clicked = col1.button(
    "Extract Movie Info", type="primary", use_container_width=True
)
extract_data_clicked = col2.button(
    "Extract Data", use_container_width=True
)

if extract_movie_clicked or extract_data_clicked:
    if not para.strip():
        st.warning("Please enter a paragraph first.")
    else:
        with st.spinner("Extracting movie information..."):
            try:
                prompt, parser = get_prompt_and_parser()
                formatted_prompt = prompt.invoke({"paragraph": para})
                raw_text = invoke_with_retry(formatted_prompt, api_key)
                movie_data: Movie = parser.parse(raw_text)

                if extract_movie_clicked:
                    render_movie_card(movie_data)
                else:
                    st.subheader("Structured Output")
                    render_movie_card(movie_data)
                    st.markdown("**Structured JSON Payload**")
                    st.code(movie_data.model_dump_json(indent=2), language="json")

                    st.subheader("Raw Model Output")
                    st.code(raw_text, language="text")
            except Exception as e:
                st.error(f"Extraction failed: {e}")
