"""
LLM Manager Module

Handles LLM initialization and calling for the Otho project.

Only the direct Gemini provider is wired up in this published version. The
OpenAI and Anthropic entry points are left as placeholders — fill in your own
client/SDK of choice where marked with `TODO: wire up ...`.
"""

import os
from typing import Optional

import dotenv
from google import genai

###########################################
########### LLM Initialization ############
###########################################

# Load environment variables (expects GEMINI_API_KEY in .env)
dotenv.load_dotenv()

# Direct Gemini client (reads GEMINI_API_KEY from the environment)
llm_gemini = genai.Client()

# Default model used for the direct Gemini path
DEFAULT_GEMINI_MODEL = "gemini-2.5-flash"


###########################################
########### LLM Call Functions ############
###########################################


def call_gemini(prompt: str, model: str = DEFAULT_GEMINI_MODEL) -> str:
    """
    Call Gemini directly using the Google GenAI SDK.

    Args:
        prompt: The prompt text to send to the model
        model: The Gemini model name (default: gemini-2.5-flash)

    Returns:
        The model's response as a string
    """
    response = llm_gemini.models.generate_content(
        model=model,
        contents=prompt,
    )
    return str(response.text)


def get_gemini_llm(model: str = DEFAULT_GEMINI_MODEL):
    """
    Get a LangChain-compatible Gemini LLM object for use with
    create_react_agent / .invoke().

    Args:
        model: The Gemini model name (e.g., 'gemini-2.5-flash')

    Returns:
        A LangChain ChatGoogleGenerativeAI object (not invoked)
    """
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(
        model=model,
        google_api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0.5,
    )


# ---------------------------------------------------------------------------
# Placeholder providers.
#
# OpenAI and Anthropic access are not bundled in this public release.
# Implement these with your own provider SDK if you want multi-provider support.
# ---------------------------------------------------------------------------


def get_openai_llm(model: str):
    """Placeholder. TODO: wire up your OpenAI client and return a LangChain LLM."""
    raise NotImplementedError(
        "OpenAI provider is not configured in this build. "
        "Implement get_openai_llm() with your own OpenAI client."
    )


def call_openai(model: str, prompt: str) -> str:
    """Placeholder. TODO: wire up your OpenAI client."""
    raise NotImplementedError(
        "OpenAI provider is not configured in this build. "
        "Implement call_openai() with your own OpenAI client."
    )


def get_anthropic_llm(model: str = "sonnet"):
    """Placeholder. TODO: wire up your Anthropic client and return a LangChain LLM."""
    raise NotImplementedError(
        "Anthropic provider is not configured in this build. "
        "Implement get_anthropic_llm() with your own Anthropic client."
    )


def call_anthropic(model: str, prompt: str) -> str:
    """Placeholder. TODO: wire up your Anthropic client."""
    raise NotImplementedError(
        "Anthropic provider is not configured in this build. "
        "Implement call_anthropic() with your own Anthropic client."
    )


def call_llm(llm_type: str, prompt: str, model: Optional[str] = None) -> str:
    """
    Dispatcher to call the appropriate LLM based on type.

    Only 'gemini-direct' / 'gemini' / 'google' are functional in this build;
    'openai' and 'anthropic' raise NotImplementedError until you wire up a
    provider.

    Args:
        llm_type: 'gemini-direct', 'gemini', 'google', 'openai', or 'anthropic'
        prompt: The prompt text to send to the model
        model: Optional model name

    Returns:
        The model's response as a string
    """
    if llm_type in ("gemini-direct", "gemini", "google"):
        return str(call_gemini(prompt, model or DEFAULT_GEMINI_MODEL))
    elif llm_type == "openai":
        return str(call_openai(model or "gpt-4.1", prompt))
    elif llm_type == "anthropic":
        return str(call_anthropic(model or "claude-sonnet", prompt))
    else:
        # Default to Gemini direct if type is not recognized
        print(f"LLM type '{llm_type}' not recognized. Defaulting to Gemini direct.")
        return str(call_gemini(prompt))
