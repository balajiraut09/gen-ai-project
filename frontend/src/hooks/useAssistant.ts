import { useEffect, useState } from "react";

import { DocumentRecord, QueryResponse, fetchDocuments, streamQuery, uploadDocuments } from "../services/api";

export type ChatMessage = {
  id: string;
  role: "user" | "assistant";
  content: string;
  response?: QueryResponse;
};

export function useAssistant() {
  const [documents, setDocuments] = useState<DocumentRecord[]>([]);
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchDocuments().then(setDocuments).catch(() => setError("Failed to load indexed documents."));
  }, []);

  async function handleUpload(files: File[]) {
    setError(null);
    try {
      const uploaded = await uploadDocuments(files);
      setDocuments((current) => [...uploaded, ...current]);
    } catch (uploadError) {
      setError(uploadError instanceof Error ? uploadError.message : "Upload failed.");
    }
  }

  async function ask(question: string) {
    setError(null);
    const userMessage: ChatMessage = { id: crypto.randomUUID(), role: "user", content: question };
    const assistantId = crypto.randomUUID();
    setMessages((current) => [...current, userMessage, { id: assistantId, role: "assistant", content: "" }]);
    setIsLoading(true);
    try {
      const response = await streamQuery(question, (token) => {
        setMessages((current) =>
          current.map((message) =>
            message.id === assistantId ? { ...message, content: message.content + token } : message
          )
        );
      });
      setMessages((current) =>
        current.map((message) =>
          message.id === assistantId ? { ...message, content: response.answer, response } : message
        )
      );
    } catch (queryError) {
      const message = queryError instanceof Error ? queryError.message : "Query failed.";
      setError(message);
      setMessages((current) =>
        current.map((entry) =>
          entry.id === assistantId ? { ...entry, content: `Unable to answer this request: ${message}` } : entry
        )
      );
    } finally {
      setIsLoading(false);
    }
  }

  return { documents, messages, isLoading, error, handleUpload, ask };
}
