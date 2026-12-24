from enums.LLMEnum import OllamaRoleEnum

from ..LLMInterface import LLMInterface
import logging
import httpx
from ....enums import DocumentTypeEnum

class OllamaProvider(LLMInterface):

    def __init__(self, api_url: str | None = None,
                 default_input_max_characters: int = 1000):

        self.api_url = api_url

        self.default_input_max_characters = default_input_max_characters

        self.generation_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None

        self.client = httpx.Client(timeout=30.0)
        self.enum = OllamaRoleEnum
        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.logger.warning(
            "Text generation is not configured for OllamaProvider"
        )

    def set_embedding_model(self, model_id: str, embedding_size: int):

        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()

    def generate_text(self, prompt: str, chat_history: list = [],
                      max_output_tokens: int | None = None,
                      temperature: float | None = None):

        self.logger.warning(
            "Text generation is not implemented in OllamaProvider"
        )
        return None

    def embed_text(self, text: str, document_type: str | None = None):

        if not self.client:
            self.logger.error("Ollama client was not set")
            return None

        if not self.embedding_model_id:
            self.logger.error("Embedding model for Ollama was not set")
            return None

        try:
            response = self.client.post(
                url=f"{self.api_url}/api/embed",
                json={
                    "model": self.embedding_model_id,
                    "input": self.process_text(text)
                }
            )

            response.raise_for_status()

            data = response.json()

            if not data or not data.get("embeddings"):
                self.logger.error("Error while embedding text with Ollama")
                return None

            vector = data["embeddings"][0]

            if len(vector) != self.embedding_size:
                self.logger.error(
                    f"Embedding dimension mismatch: "
                    f"expected {self.embedding_size}, received {len(vector)}"
                )
                return None

            return vector

        except httpx.HTTPError as e:
            self.logger.error(f"Ollama embedding error: {e}")
            return None

    def constructor_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "text": self.process_text(prompt)
        }
