export type DocumentRecord = {
  id: string;
  filename: string;
  sha256: string;
  pages: number;
  upload_time: string;
  status: string;
  summary?: string | null;
};

export type SourceChunk = {
  chunk_id: string;
  document_id: string;
  page: number;
  text: string;
  score?: number | null;
};

export type QueryResponse = {
  answer: string;
  data: Record<string, unknown>;
  sources: SourceChunk[];
  confidence: number;
  request_id: string;
};

const API_BASE = import.meta.env.VITE_API_BASE ?? "http://localhost:8000/api";
const API_KEY = import.meta.env.VITE_API_KEY ?? "local-dev-key";

const headers = {
  "x-api-key": API_KEY
};

export async function fetchDocuments(): Promise<DocumentRecord[]> {
  const response = await fetch(`${API_BASE}/docs`, { headers });
  if (!response.ok) throw new Error("Failed to fetch documents");
  return response.json();
}

export async function uploadDocuments(files: File[]): Promise<DocumentRecord[]> {
  const form = new FormData();
  files.forEach((file) => form.append("files", file));
  const response = await fetch(`${API_BASE}/upload`, {
    method: "POST",
    headers,
    body: form
  });
  if (!response.ok) throw new Error("Upload failed");
  const data = await response.json();
  return data.documents;
}

export async function streamQuery(
  question: string,
  onToken: (token: string) => void
): Promise<QueryResponse> {
  const response = await fetch(`${API_BASE}/query/stream`, {
    method: "POST",
    headers: {
      ...headers,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ question, mode: "qa" })
  });
  if (!response.ok) {
    let detail = "Query failed";
    try {
      const payload = await response.json();
      detail =
        typeof payload?.detail === "string"
          ? payload.detail
          : Array.isArray(payload?.detail)
            ? payload.detail.map((item: { msg?: string }) => item.msg).filter(Boolean).join(", ")
            : detail;
    } catch {
      detail = `${detail} (${response.status})`;
    }
    throw new Error(detail);
  }
  if (!response.body) throw new Error("Streaming not supported");

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  let finalResponse: QueryResponse | null = null;

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    buffer += decoder.decode(value, { stream: true });
    const events = buffer.split("\n\n");
    buffer = events.pop() ?? "";
    for (const event of events) {
      const line = event.replace(/^data:\s*/, "");
      if (!line) continue;
      const parsed = JSON.parse(line);
      if (parsed.token) onToken(parsed.token);
      if (parsed.done) finalResponse = parsed.response;
    }
  }

  if (!finalResponse) throw new Error("No final response received");
  return finalResponse;
}
