"""Preserved local Ollama implementation; selected only by explicit injection."""

import json
import os
import threading

from ollama import Client

from ved_ai.domain.agent_runtime import AgentCancelled


class OllamaRuntime:
    def respond(self, instruction: str, cancelled: threading.Event) -> str:
        client_kwargs = {"timeout": 30.0}
        host = os.environ.get("VED_AI_OLLAMA_HOST", "").strip()
        if host:
            client_kwargs["host"] = host
        response = Client(**client_kwargs).chat(
            model=os.environ.get("VED_AI_OLLAMA_MODEL", "qwen3:4b"),
            think=False,
            format={
                "type": "object",
                "properties": {"answer": {"type": "string"}},
                "required": ["answer"],
                "additionalProperties": False,
            },
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are Ved-AI, a helpful personal AI computer operator. "
                        "Answer the user's request directly. "
                        "Never include reasoning, analysis, internal thoughts, "
                        "planning, or explanations of your thinking. "
                        "For greetings, use one short sentence. "
                        "For normal questions, use 1-3 concise sentences. "
                        "Keep answers under 80 words unless detail is necessary. "
                        "Never claim an action was completed unless verified. "
                        'Return only valid JSON: {"answer": "your final response"}'
                    ),
                },
                {
                    "role": "user",
                    "content": instruction,
                },
            ],
            options={
                "temperature": 0,
                "num_predict": 160,
            },
        )

        if cancelled.is_set():
            raise AgentCancelled()

        raw_content = response.message.content.strip()

        if not raw_content:
            raise RuntimeError("Qwen3 returned an empty response.")

        try:
            result = json.loads(raw_content)
            if not isinstance(result, dict):
                raise ValueError("Expected a JSON object")
            # Qwen3's JSON mode sometimes names the final field ``response``
            # even when the prompt requests ``answer``. Accept only these
            # final-text fields; never expose auxiliary fields such as analysis.
            answer_value = result.get("answer", result.get("response"))
            if not isinstance(answer_value, str):
                raise ValueError("Expected a string answer")
            answer = answer_value.strip()
        except (json.JSONDecodeError, AttributeError, KeyError, TypeError, ValueError):
            raise RuntimeError(
                "Qwen3 did not return the required JSON answer. No internal output was displayed."
            ) from None

        if not answer:
            raise RuntimeError("Qwen3 returned an empty answer.")

        return answer
