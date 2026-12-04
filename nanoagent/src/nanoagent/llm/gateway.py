"""An OpenAI-compatible gateway's LLM configuration, such as the one RUSH Lab's terminal presets.

RUSH Lab's Harness terminal cannot reach model providers directly: every call goes through its
gateway, whose address and key it sets as ``OPENAI_BASE_URL`` and ``OPENAI_API_KEY`` (and the
model as ``RUSH_MODEL``). This config reads those variables when the run starts, so a run file can
name the gateway without holding a URL or a key.
"""

import os
from dataclasses import dataclass

from omegaconf import MISSING
from slimconfig import Config

from nanoagent.runtime.config import ModelConfig


@dataclass
class GatewayConfig(Config):
    # The model's name at the gateway; null reads it from model_env.
    model: str | None = MISSING
    model_env: str = MISSING
    base_url_env: str = MISSING
    api_key_env: str = MISSING
    max_tokens: int | None = MISSING
    temperature: float | None = MISSING
    max_attempts: int = MISSING
    read_timeout: float = MISSING
    input_price: float = MISSING
    output_price: float = MISSING

    def resolved_model(self) -> str:
        model = self.model or os.environ.get(self.model_env, "")
        if not model:
            raise ValueError(f"no model: set llm.model or the {self.model_env} environment variable")
        return model

    def runtime(self) -> ModelConfig:
        base_url = os.environ.get(self.base_url_env, "")
        if not base_url:
            raise ValueError(f"the {self.base_url_env} environment variable is not set")
        return ModelConfig(
            model=self.resolved_model(),
            provider="sglang",  # the OpenAI-compatible /v1 client; it needs base_url and sends api_key
            base_url=base_url,
            api_key=os.environ.get(self.api_key_env) or "none",
            aws_region=None,
            aws_profile=None,
            temperature=self.temperature,
            max_tokens=self.max_tokens,
            request_timeout=self.read_timeout,
            max_retries=self.max_attempts - 1,
            extra_body=[],
            input_price=self.input_price,
            output_price=self.output_price,
        )

    def __post_init__(self) -> None:
        if isinstance(self.max_attempts, int) and self.max_attempts < 1:
            raise ValueError("gateway max_attempts must be >= 1")


__all__ = ["GatewayConfig"]
