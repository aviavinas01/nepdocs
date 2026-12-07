const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export async function askNepDocs(question: string, fiscalYear?: string) {
  const response = await fetch(`${API_URL}/api/v1/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      question,
      fiscal_year: fiscalYear || null,
    }),
  });
  if (!response.ok) {
    throw new Error(`Backend returned ${response.status}`);
  }
  return response.json();
}
