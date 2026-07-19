import logging
from app.config import get_settings
from app.core.exceptions import LLMError

logger = logging.getLogger("needmint")


class WatsonxService:
    def __init__(self) -> None:
        self.settings = get_settings()
        self.model = None
        self.available = False

        if self.settings.is_watsonx_configured and not self.settings.demo_mode:
            self._initialize()
        else:
            logger.info("Running in DEMO_MODE. Watsonx service is disabled.")

    def _initialize(self) -> None:
        try:
            from ibm_watsonx_ai.foundation_models import ModelInference
            from ibm_watsonx_ai import Credentials

            credentials = Credentials(
                api_key=self.settings.watsonx_api_key,
                url=self.settings.watsonx_url
            )

            params = {
                "max_new_tokens": 1000,
                "temperature": 0.2
            }

            self.model = ModelInference(
                model_id="meta-llama/llama-3-3-70b-instruct",
                credentials=credentials,
                project_id=self.settings.watsonx_project_id,
                params=params
            )

            self.available = True

            logger.info(
                "Successfully initialized IBM watsonx.ai "
                "Llama 3.3 70B model."
            )

        except Exception as e:
            logger.warning(
                f"Failed to initialize IBM watsonx.ai: {e}. "
                "Falling back to DEMO_MODE."
            )
            self.model = None
            self.available = False

    def generate_text(self, prompt: str) -> str:
        if not self.available or not self.model:
            raise LLMError(
                "watsonx.ai model inference is not available. "
                "Ensure correct credentials in .env."
            )

        try:
            result = self.model.generate_text(prompt=prompt)
            return result

        except Exception as e:
            logger.error(
                f"watsonx.ai text generation failed: {e}"
            )
            raise LLMError(
                f"watsonx.ai generation error: {str(e)}"
            )

    def is_available(self) -> bool:
        return self.available


watsonx_service = WatsonxService()