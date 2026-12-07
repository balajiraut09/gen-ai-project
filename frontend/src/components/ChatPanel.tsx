import { FormEvent, useState } from "react";

import { ChatMessage } from "../hooks/useAssistant";

type Props = {
  messages: ChatMessage[];
  isLoading: boolean;
  error: string | null;
  onAsk: (question: string) => Promise<void>;
};

export function ChatPanel({ messages, isLoading, error, onAsk }: Props) {
  const [question, setQuestion] = useState("");

  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    if (!question.trim()) return;
    const value = question;
    setQuestion("");
    await onAsk(value);
  }

  return (
    <section className="flex h-[75vh] flex-col rounded-[32px] border border-ink/10 bg-white/80 p-6 shadow-panel backdrop-blur">
      <div className="mb-5 flex items-center justify-between">
        <div>
          <h1 className="font-display text-2xl">Multi-Document AI Assistant</h1>
          <p className="text-sm text-ink/65">Open-source RAG with provenance, confidence, and streaming output.</p>
        </div>
      </div>

      {error && (
        <div className="mb-4 rounded-2xl border border-signal/20 bg-signal/10 px-4 py-3 text-sm text-signal">
          {error}
        </div>
      )}

      <div className="flex-1 space-y-4 overflow-y-auto pr-1">
        {messages.map((message) => (
          <article
            key={message.id}
            className={`max-w-[85%] rounded-3xl px-5 py-4 ${
              message.role === "user" ? "ml-auto bg-accent text-white" : "bg-canvas"
            }`}
          >
            <p className="whitespace-pre-wrap text-sm leading-6">{message.content || (isLoading ? "Thinking..." : "")}</p>
            {message.response && (
              <div className="mt-3 border-t border-ink/10 pt-3 text-xs text-ink/70">
                Confidence: {Math.round(message.response.confidence * 100)}%
                <div className="mt-2">
                  Sources: {message.response.sources.map((source) => `${source.document_id}#p${source.page}`).join(", ")}
                </div>
              </div>
            )}
          </article>
        ))}
      </div>

      <form onSubmit={handleSubmit} className="mt-5 flex gap-3">
        <input
          className="flex-1 rounded-2xl border border-ink/10 bg-canvas px-4 py-3 text-sm outline-none focus:border-accent"
          placeholder="Ask across all indexed documents..."
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          minLength={1}
        />
        <button
          className="rounded-2xl bg-signal px-5 py-3 text-sm font-medium text-white disabled:opacity-60"
          disabled={isLoading}
          type="submit"
        >
          {isLoading ? "Streaming..." : "Send"}
        </button>
      </form>
    </section>
  );
}
