"""Generate README text with the Gemini REST API."""

from urllib.parse import quote

from readmesmith.providers.base import Provider, ProviderError, post_json
from readmesmith.scanner import ProjectInfo


class GeminiProvider(Provider):
    name = "gemini"
    default_model = "gemini-3.5-flash"
    api_key_env = "GEMINI_API_KEY"

    def generate(self, prompt: str, info: ProjectInfo) -> str:
        model = quote(self.model.removeprefix("models/"), safe="")
        data = post_json(
            f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent",
            {"contents": [{"parts": [{"text": prompt}]}]},
            {"x-goog-api-key": self.api_key()},
        )
        try:
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(part.get("text", "") for part in parts if not part.get("thought"))
        except (KeyError, IndexError, TypeError, AttributeError) as err:
            raise ProviderError("Gemini returned no usable content.") from err
        if not text.strip():
            raise ProviderError("Gemini returned no text.")
        return text
