"""
Ultimate Factory — Central Configuration
All settings loaded from environment variables / .env file.
"""

from __future__ import annotations

import os
from enum import Enum
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings


class LLMProvider(str, Enum):
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    AZURE_OPENAI = "azure_openai"
    GOOGLE = "google"
    OPENROUTER = "openrouter"
    OLLAMA = "ollama"


class Settings(BaseSettings):
    """Platform-wide settings — single source of truth."""

    # ── LLM Provider Keys ─────────────────────────────────────────
    anthropic_api_key: str = ""
    openai_api_key: str = ""
    google_api_key: str = ""
    openrouter_api_key: str = ""

    # Azure OpenAI / EY Incubator
    eyq_incubator_endpoint: str = ""
    eyq_incubator_key: str = ""
    eyq_model: str = "gpt-5.1"
    eyq_api_version: str = "2024-02-15-preview"

    # Ollama (local)
    ollama_base_url: str = "http://localhost:11434"

    # ── Default Model Routing ─────────────────────────────────────
    default_provider: LLMProvider = LLMProvider.ANTHROPIC
    default_model: str = "claude-sonnet-4-6"
    coding_model: str = "claude-sonnet-4-6"
    reasoning_model: str = "claude-opus-4-6"
    fast_model: str = "claude-haiku-4-5"

    # ── Database ──────────────────────────────────────────────────
    supabase_url: str = ""
    supabase_key: str = ""
    database_url: str = "sqlite:///./factory.db"

    # ── Vector Store ──────────────────────────────────────────────
    chroma_persist_path: str = "./chroma_data"

    # ── Execution Sandbox ─────────────────────────────────────────
    docker_host: str = "unix:///var/run/docker.sock"
    sandbox_timeout: int = 120
    sandbox_memory_limit: str = "512m"
    sandbox_cpu_limit: float = 1.0

    # ── Web Search ────────────────────────────────────────────────
    tavily_api_key: str = ""
    brave_api_key: str = ""

    # ── Observability ─────────────────────────────────────────────
    log_level: str = "INFO"
    log_format: str = "json"  # "json" or "console"

    # ── API Server ────────────────────────────────────────────────
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # ── Cost Tracking ─────────────────────────────────────────────
    max_cost_per_task: float = 10.0  # USD
    max_cost_per_project: float = 100.0  # USD

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }

    def get_provider_key(self, provider: LLMProvider) -> str:
        """Return the API key for a given provider."""
        mapping = {
            LLMProvider.ANTHROPIC: self.anthropic_api_key,
            LLMProvider.OPENAI: self.openai_api_key,
            LLMProvider.AZURE_OPENAI: self.eyq_incubator_key,
            LLMProvider.GOOGLE: self.google_api_key,
            LLMProvider.OPENROUTER: self.openrouter_api_key,
            LLMProvider.OLLAMA: "not-needed",
        }
        return mapping.get(provider, "")

    def has_provider(self, provider: LLMProvider) -> bool:
        """Check if a provider's credentials are configured."""
        if provider == LLMProvider.OLLAMA:
            return True  # Always available if Ollama is running
        if provider == LLMProvider.AZURE_OPENAI:
            return bool(self.eyq_incubator_endpoint and self.eyq_incubator_key)
        return bool(self.get_provider_key(provider))


# Singleton — import this everywhere
settings = Settings()
