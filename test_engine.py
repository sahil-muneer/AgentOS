
from core.llm import LLMEngine

engine = LLMEngine()

print("Testing AgentOS AI Engine...")
print("-" * 50)

result = engine.generate([
    {
        "role": "system",
        "content": "You are AgentOS, developed by Sahil."
    },
    {
        "role": "user",
        "content": "Introduce yourself in two sentences."
    }
])

print("Success:", result["success"])
print("Model:", result["model"])
print("Response:", result["response"])
print("Response Time:", result["response_time"], "seconds")
