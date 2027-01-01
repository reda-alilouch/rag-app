from typing import List, Union
from ..LLMInterface import LLMInterface
import logging
import httpx
from ....enums import OllamaRoleEnum

class OllamaProvider(LLMInterface):

    def __init__(self, api_url: str | None = None,
                 default_input_max_characters: int = 1000,
                 default_generation_temperature: float = 0.1):

        self.api_url = api_url

        self.default_input_max_characters = default_input_max_characters
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None

        self.client = httpx.Client(timeout=1400.0)
        self.enum = OllamaRoleEnum
        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.generation_model_id = model_id

    def set_embedding_model(self, model_id: str, embedding_size: int):

        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()

    def generate_text(self, prompt: str, chat_history: list = [],
                      max_output_tokens: int | None = None,
                      temperature: float | None = None):

        if not self.generation_model_id:
            self.logger.error("Generation model for Ollama was not set")
            return None

        try:
            messages = []

            for message in chat_history:
                role = message.get("role")
                content = message.get("content", message.get("text"))

                if role and content is not None:
                    messages.append({
                        "role": role,
                        "content": content
                    })

            messages.append({
                "role": "user",
                "content": prompt
            })

            payload = {
                "model": self.generation_model_id,
                "messages": messages,
                "stream": False
            }

            options = {}

            if max_output_tokens is not None:
                options["num_predict"] = max_output_tokens

            if temperature is None:
                temperature = self.default_generation_temperature

            if temperature is not None:
                options["temperature"] = temperature

            if options:
                payload["options"] = options

            response = self.client.post(
                url=f"{self.api_url}/api/chat",
                json=payload
            )

            response.raise_for_status()

            data = response.json()

            answer = data.get("message", {}).get("content")

            if not answer:
                self.logger.error("Ollama returned an empty response")
                return None

            return answer

        except httpx.HTTPError as e:
            self.logger.exception(f"Ollama generation error: {e}")
            return None

        except (ValueError, KeyError, TypeError) as e:
            self.logger.exception(f"Invalid Ollama response: {e}")
            return None 


    def embed_text(self, text: Union[str, List[str]], document_type: str | None = None):

        if not self.client:
            self.logger.error("Ollama client was not set")
            return None

        if isinstance(text, str):
            text = [text]

        if not self.embedding_model_id:
            self.logger.error("Embedding model for Ollama was not set")
            return None

        try:
            response = self.client.post(
                url=f"{self.api_url}/api/embed",
                json={
                    "model": self.embedding_model_id,
                    "input": [self.process_text(t) for t in text],
                }
            )

            response.raise_for_status()
            data = response.json()

            embeddings = data.get("embeddings")

            if not embeddings:
                self.logger.error("Error while embedding text with Ollama")
                return None

            if len(embeddings) != len(text):
                self.logger.error("Embedding count does not match input count")
                return None

            return embeddings

        except Exception as e:
            self.logger.error(f"Error while embedding text with Ollama: {e}")
            return None

    def constructor_prompt(self, prompt: str, role: str):
        return {
            "role": role,
            "text": self.process_text(prompt)
        }
