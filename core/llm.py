
import time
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

    def generate(self, messages):
        start_time = time.perf_counter()

        try:
            response = self.client.chat(
                model=self.model,
                messages=messages,
                options={
    "temperature": TEMPERATURE,
    "num_ctx": CONTEXT_WINDOW,
    "num_predict": 1024
}
            )

            elapsed_time = round(
                time.perf_counter() - start_time, 2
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
                    time.perf_counter() - start_time, 2
                )
            }
