from ..LLMInterface import LLMInterface
import logging
import voyageai
from ....enums import DocumentTypeEnum


class VoyageProvider(LLMInterface):

    def __init__(self, api_key: str, default_input_max_characters: int = 1000,
                    default_generation_max_output_tokens: int=1000,
                    default_generation_temperature: float=0.1
                ):

        self.api_key = api_key

        self.default_input_max_characters = default_input_max_characters
        self.default_generation_max_output_tokens = default_generation_max_output_tokens
        self.default_generation_temperature = default_generation_temperature

        self.generation_model_id = None

        self.embedding_model_id = None
        self.embedding_size = None

        self.client = voyageai.Client(api_key = api_key)

        self.logger = logging.getLogger(__name__)

    def set_generation_model(self, model_id: str):
        self.logger.warning(
            "Voyage AI does not support text generation"
        )

    def set_embedding_model(self, model_id: str, embedding_size: int):
        print("Embedding model:", model_id)
        print("Embedding size received:", embedding_size)

        self.embedding_model_id = model_id
        self.embedding_size = embedding_size

    def process_text(self, text: str):
        return text[:self.default_input_max_characters].strip()

    def generate_text(self, prompt: str, chat_history: list = [], 
                       max_output_tokens: int | None = None, 
                      temperature: float | None = None
                    ):

        self.logger.error("Text generation is not supported by Voyage AI")
        return None

    def embed_text(self, text: str, document_type: str | None = None):

        if not self.client:
            self.logger.error("Voyage client was not set")
            return None 

        if not self.embedding_model_id:
            self.logger.error("Embedding model for Voyage was not set")
            return None

        input_type = "document"

        if document_type == DocumentTypeEnum.QUERY.value:
            input_type = "query"

        try:
            response = self.client.embed(
                texts=[self.process_text(text)],
                model=self.embedding_model_id,
                input_type=input_type,
                output_dimension=self.embedding_size,
                output_dtype="float"
            )

            if not response or not response.embeddings:
                self.logger.error("Error while embedding text with Voyage")
                return None 

            return response.embeddings[0]

        except Exception as e:
            self.logger.error(f"Voyage embedding error: {e}")
            return None

    def constructor_prompt(self, prompt: str, role: str):
        self.logger.error("Prompt construction is not supported by Voyage AI")
        return None

    def test_embedding(self):
        try:
            response = self.client.embed(
                texts=["Hello, this is a test"],
                model=self.embedding_model_id,
                input_type="query",
                output_dimension=self.embedding_size
            )

            embedding = response.embeddings[0]

            print("Embedding generated successfully")
            print("Dimension:", len(embedding))

            return embedding

        except Exception as e:
            self.logger.exception(
                f"Voyage test failed: {e}"
            )
            return None