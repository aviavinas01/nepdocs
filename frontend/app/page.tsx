"use client";

import { useState } from "react";

import { askNepDocs } from "../lib/api";
import type { ChatResponse } from "../types/chat";

export default function Home() {
  const [question, setQuestion] = useState("");
  const [fiscalYear, setFiscalYear] = useState("");
  const [answer, setAnswer] = useState<ChatResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function submit() {
    if (!question.trim()) return;
    setLoading(true);
    setError("");
    setAnswer(null);
    try {
      setAnswer(await askNepDocs(question, fiscalYear));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Could not reach NepDocs.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="shell">
      <nav className="nav" aria-label="Main navigation">
        <div className="brand">
          Nep<span className="brand-mark">Docs</span>
        </div>
        <div className="nav-links">
          <a href="#search">Search</a>
          <a href="/documents">Documents</a>
          <a href="/evaluation">Evaluation</a>
        </div>
      </nav>

      <header className="hero">
        <h1>नेपालको कर तथा श्रम नियम, विश्वसनीय स्रोतसँग।</h1>
        <p>
          Nepali and English questions grounded in indexed tax, payroll,
          VAT, and labour documents with page-level citations.
        </p>
      </header>

      <section id="search" className="chat-card">
        <div className="chat-row">
          <textarea
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            placeholder="आयकर दफा ११ सम्बन्धी प्रश्न लेख्नुहोस्..."
            aria-label="Question"
          />
          <select
            value={fiscalYear}
            onChange={(event) => setFiscalYear(event.target.value)}
            aria-label="Fiscal year"
          >
            <option value="">Fiscal year</option>
            <option value="2083/84">2083/84</option>
            <option value="2082/83">2082/83</option>
          </select>
          <button type="button" onClick={submit} disabled={loading}>
            {loading ? "Searching..." : "Ask NepDocs"}
          </button>
        </div>

        {error && <div className="answer">Error: {error}</div>}
        {answer && (
          <div className="answer">
            <strong>{answer.answer}</strong>
            {answer.citations.length > 0 && (
              <div className="source-grid">
                {answer.citations.map((citation) => (
                  <article className="source" key={citation.chunk_id}>
                    <strong>{citation.document_title}</strong>
                    <div>
                      <small>
                        Section {citation.section ?? "—"}
                        {citation.page ? ` · Page ${citation.page}` : ""}
                      </small>
                    </div>
                  </article>
                ))}
              </div>
            )}
          </div>
        )}
      </section>

      <footer className="disclaimer">
        Experimental legal information assistant. Verify important conclusions
        against official sources or a qualified professional.
      </footer>
    </main>
  );
}
