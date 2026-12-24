from ...enums import LLMEnum
from .providers import OpenAIProvider, CoHereProvider, VoyageProvider, OllamaProvider
from src.helpers.config import Settings

class LLMProviderFactory:
    def __init__(self, config: Settings):
        self.config = config

    def create(self, provider: str):
        if provider == LLMEnum.OPENAI.value:
            return OpenAIProvider(
                api_key = self.config.OPENAI_API_KEY,
                api_url = self.config.OPENAI_API_URL,
                default_input_max_characters = self.config.INPUT_DAFAULT_MAX_CHARACTERS,
                default_generation_max_output_tokens = self.config.GENERATION_DAFAULT_MAX_TOKENS,
                default_generation_temperature = self.config.GENERATION_DAFAULT_TEMPERATURE
            )

        if provider == LLMEnum.COHERE.value:
            return CoHereProvider(
                api_key = self.config.COHERE_API_KEY,
                default_input_max_characters = self.config.INPUT_DAFAULT_MAX_CHARACTERS,
                default_generation_max_output_tokens = self.config.GENERATION_DAFAULT_MAX_TOKENS,
                default_generation_temperature = self.config.GENERATION_DAFAULT_TEMPERATURE
            )

        if provider == LLMEnum.VOYAGE.value:
            return VoyageProvider(
                api_key = self.config.VOYAGE_API_KEY,
                default_input_max_characters = self.config.INPUT_DAFAULT_MAX_CHARACTERS,
                default_generation_max_output_tokens = self.config.GENERATION_DAFAULT_MAX_TOKENS,
                default_generation_temperature = self.config.GENERATION_DAFAULT_TEMPERATURE
            )

        if provider == LLMEnum.OLLAMA.value:
            return OllamaProvider(
                api_url = self.config.OLLAMA_API_URL,
                default_input_max_characters = self.config.INPUT_DAFAULT_MAX_CHARACTERS
            )

        return None