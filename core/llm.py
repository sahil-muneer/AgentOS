"""
AgentOS - Local LLM Engine
Real-Time Streaming Support
Developed by Sahil Muneer Nowsheri
"""

import json
import time

import httpx
from ollama import Client

from core.config import (
    MODEL_NAME,
    OLLAMA_HOST,
    TEMPERATURE,
    CONTEXT_WINDOW
)


class LLMEngine:

    def __init__(self):

        self.model = MODEL_NAME

        self.client = Client(
            host=OLLAMA_HOST,
            timeout=120
        )

    # ==========================================
    # MODEL CONFIGURATION
    # ==========================================

    @staticmethod
    def options():

        return {
            "temperature": TEMPERATURE,
            "num_ctx": CONTEXT_WINDOW,
            "num_predict": 1024
        }

    # ==========================================
    # STANDARD RESPONSE GENERATION
    # ==========================================

    def generate(self, messages):

        start_time = time.perf_counter()

        try:

            response = self.client.chat(
                model=self.model,
                messages=messages,
                options=self.options()
            )

            elapsed_time = round(
                time.perf_counter() - start_time,
                2
            )

            return {
                "success": True,
                "response": response["message"]["content"],
                "model": self.model,
                "response_time": elapsed_time
            }

        except Exception as error:

            return {
                "success": False,
                "response": str(error),
                "model": self.model,
                "response_time": round(
                    time.perf_counter() - start_time,
                    2
                )
            }

    # ==========================================
    # REAL-TIME RESPONSE STREAMING
    # ==========================================

    async def stream(self, messages):

        """
        Stream response chunks from Ollama.
        Reject incomplete or interrupted responses.
        """

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True,
            "options": self.options()
        }

        async with httpx.AsyncClient(
            timeout=120,
            trust_env=False
        ) as client:

            async with client.stream(
                "POST",
                OLLAMA_HOST.rstrip("/") + "/api/chat",
                json=payload
            ) as response:

                response.raise_for_status()

                async for line in response.aiter_lines():

                    if not line.strip():
                        continue

                    part = json.loads(line)

                    if "error" in part:

                        raise RuntimeError(
                            "Ollama generation failed."
                        )

                    content = part["message"]["content"]

                    if not isinstance(content, str):

                        raise ValueError(
                            "Invalid model response."
                        )

                    if content:

                        yield content

                    if part.get("done") is True:

                        if part.get("done_reason") == "length":

                            raise RuntimeError(
                                "Model output limit reached."
                            )

                        return

        raise RuntimeError(
            "Incomplete Ollama stream."
        )