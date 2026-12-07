from app.schemas.response import GroundedAnswer


def validate_citations(
    response: GroundedAnswer,
    retrieved_chunks: list[dict],
) -> GroundedAnswer:
    by_chunk_id = {
        str(chunk.get("chunk_id")): chunk
        for chunk in retrieved_chunks
        if chunk.get("chunk_id")
    }
    validated = []
    for citation in response.citations:
        source = by_chunk_id.get(citation.chunk_id)
        if source is None:
            continue
        page = citation.page
        if page is not None:
            page_start = source.get("page_start")
            page_end = source.get("page_end")
            if page_start is not None and page_end is not None:
                if not page_start <= page <= page_end:
                    page = None
        validated.append(
            citation.model_copy(
                update={
                    "document_id": str(source.get("document_id", citation.document_id)),
                    "document_title": str(
                        source.get("document_title", citation.document_title)
                    ),
                    "section": source.get("section", citation.section),
                    "subsection": source.get("subsection", citation.subsection),
                    "page": page,
                    "source_url": source.get("source_url", citation.source_url),
                }
            )
        )

    valid_claims = []
    for claim in response.claims:
        ids = [chunk_id for chunk_id in claim.citation_chunk_ids if chunk_id in by_chunk_id]
        if ids:
            valid_claims.append(claim.model_copy(update={"citation_chunk_ids": ids}))

    status = response.evidence_status
    if status not in {"sufficient", "insufficient", "conflicting"}:
        status = "insufficient"
    if not validated:
        status = "insufficient"

    return response.model_copy(
        update={
            "citations": validated,
            "claims": valid_claims,
            "evidence_status": status,
        }
    )