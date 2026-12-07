import json

from app.generation.citations import validate_citations
from app.generation.llm import LlmProvider
from app.generation.prompts import SYSTEM_PROMPT, build_user_prompt
from app.schemas.response import GroundedAnswer


REFUSAL = GroundedAnswer(
    answer="उपलब्ध प्रमाणमा यो प्रश्नको विश्वसनीय उत्तर दिन पर्याप्त आधार भेटिएन।",
    fiscal_year=None,
    citations=[],
    claims=[],
    evidence_status="insufficient",
    limitations=[
        "Retrieved evidence was empty or insufficient.",
        "No legal provision or tax rate was inferred.",
    ],
)


class GroundedGenerator:
    def __init__(self, provider: LlmProvider) -> None:
        self.provider = provider

    def generate(
        self,
        question: str,
        retrieved_chunks: list[dict],
    ) -> GroundedAnswer:
        if not retrieved_chunks:
            return REFUSAL.model_copy(deep=True)

        raw = self.provider.generate(
            SYSTEM_PROMPT,
            build_user_prompt(question, retrieved_chunks),
        )
        try:
            payload = json.loads(raw)
            response = GroundedAnswer.model_validate(payload)
        except (json.JSONDecodeError, ValueError):
            return GroundedAnswer(
                answer="उत्तर निर्माण भयो, तर संरचित प्रमाण-पुष्टि पास गर्न सकिएन।",
                fiscal_year=None,
                citations=[],
                claims=[],
                evidence_status="insufficient",
                limitations=["The model did not return valid structured JSON."],
            )
        return validate_citations(response, retrieved_chunks)
