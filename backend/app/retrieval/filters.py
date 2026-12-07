from qdrant_client.http import models


def build_applicability_filter(
    *,
    fiscal_year: str | None = None,
    document_status: str | None = None,
    language: str | None = None,
) -> models.Filter | None:
    conditions: list[models.FieldCondition] = []
    if fiscal_year:
        conditions.append(
            models.FieldCondition(
                key="fiscal_year",
                match=models.MatchValue(value=fiscal_year),
            )
        )
    if document_status:
        conditions.append(
            models.FieldCondition(
                key="document_status",
                match=models.MatchValue(value=document_status),
            )
        )
    if language:
        conditions.append(
            models.FieldCondition(
                key="language",
                match=models.MatchValue(value=language),
            )
        )
    return models.Filter(must=conditions) if conditions else None