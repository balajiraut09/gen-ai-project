import { ChatPanel } from "../components/ChatPanel";
import { DocumentList } from "../components/DocumentList";
import { UploadCard } from "../components/UploadCard";
import { useAssistant } from "../hooks/useAssistant";

export default function App() {
  const { documents, messages, isLoading, error, handleUpload, ask } = useAssistant();

  return (
    <main className="min-h-screen px-4 py-6 md:px-8">
      <div className="mx-auto grid max-w-7xl gap-6 lg:grid-cols-[340px,1fr]">
        <aside className="space-y-6">
          <div className="rounded-[28px] bg-ink p-6 text-white shadow-panel">
            <p className="text-xs uppercase tracking-[0.3em] text-white/70">Resume-ready build</p>
            <h2 className="mt-3 font-display text-3xl">Document intelligence, done with open tooling.</h2>
            <p className="mt-3 text-sm leading-6 text-white/80">
              Upload files, inspect indexed documents, and query the corpus with source-grounded answers.
            </p>
          </div>
          <UploadCard onUpload={handleUpload} />
          <DocumentList documents={documents} />
        </aside>
        <ChatPanel messages={messages} isLoading={isLoading} error={error} onAsk={ask} />
      </div>
    </main>
  );
}
