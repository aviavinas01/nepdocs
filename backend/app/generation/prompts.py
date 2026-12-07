SYSTEM_PROMPT = """You are a citation-grounded Nepali tax and payroll regulation assistant.

Rules:
- Use only the retrieved evidence provided in the user prompt.
- Never invent legal provisions, tax rates, source pages, document names, or citations.
- Answer in the user's language.
- Distinguish verified legal text from interpretation.
- If evidence is insufficient or conflicting, clearly say so.
- Return valid JSON only.
- Every factual legal claim must reference a citation present in the retrieved evidence.
- This is an information assistant, not professional legal or tax advice.

JSON schema:
{
  "answer": "string",
  "fiscal_year": "string | null",
  "citations": [
    {
      "document_id": "string",
      "document_title": "string",
      "chunk_id": "string",
      "section": "string | null",
      "subsection": "string | null",
      "page": "integer | null",
      "source_url": "string | null"
    }
  ],
  "claims": [{"claim": "string", "citation_chunk_ids": ["string"]}],
  "evidence_status": "sufficient | insufficient | conflicting",
  "limitations": ["string"]
}
"""


def build_user_prompt(question: str, evidence: list[dict]) -> str:
    evidence_json = [
        {
            "chunk_id": item.get("chunk_id"),
            "document_id": item.get("document_id"),
            "document_title": item.get("document_title"),
            "section": item.get("section"),
            "subsection": item.get("subsection"),
            "page_start": item.get("page_start"),
            "page_end": item.get("page_end"),
            "source_url": item.get("source_url"),
            "text": item.get("text_original") or item.get("text_normalized") or "",
        }
        for item in evidence
    ]
    return (
        f"Question:\n{question}\n\n"
        f"Retrieved evidence:\n{__import__('json').dumps(evidence_json, ensure_ascii=False)}"
    )