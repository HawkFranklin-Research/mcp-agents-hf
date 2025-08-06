from smolagents import OpenAIServerModel, LiteLLMModel, InferenceClientModel
from src.config import (
    OPENAI_API_KEY,
    NEBIUS_API_KEY,
    SAMBANOVA_API_KEY,
)


openai_model = OpenAIServerModel(
    model_id="gpt-4.1-mini",
    api_key=OPENAI_API_KEY,
)


nebius_model = InferenceClientModel(
    provider="nebius",
    model_id="Qwen/Qwen2.5-Coder-32B-Instruct",
    # model_id="Qwen/Qwen2.5-72B-Instruct",
    # model_id="Qwen/Qwen3-235B-A22B",
    api_key=NEBIUS_API_KEY,
)

sambanova_model = InferenceClientModel(
    provider="sambanova",
    model_id="Llama-4-Scout-17B-16E-Instruct",
    # model_id="DeepSeek-R1-Distill-Llama-70B",
    api_key=SAMBANOVA_API_KEY,
)


ollama_model = LiteLLMModel(
    # model_id="ollama_chat/qwen2.5-coder:14b-instruct-q4_K_M",
    model_id="ollama_chat/granite3.3:2b",
    api_base="http://localhost:11434",
)
