export type Citation = {
  document_id: string;
  document_title: string;
  chunk_id: string;
  section: string | null;
  subsection: string | null;
  page: number | null;
  source_url: string | null;
};

export type ChatResponse = {
  answer: string;
  fiscal_year: string | null;
  citations: Citation[];
  claims: Array<{ claim: string; citation_chunk_ids: string[] }>;
  evidence_status: "sufficient" | "insufficient" | "conflicting";
  limitations: string[];
};
