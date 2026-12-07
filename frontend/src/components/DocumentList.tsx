import { DocumentRecord } from "../services/api";

type Props = {
  documents: DocumentRecord[];
};

export function DocumentList({ documents }: Props) {
  return (
    <div className="rounded-[28px] border border-ink/10 bg-white/75 p-6 shadow-panel backdrop-blur">
      <div className="mb-4 flex items-center justify-between">
        <h2 className="font-display text-lg">Indexed Documents</h2>
        <span className="rounded-full bg-mist px-3 py-1 text-xs font-medium">{documents.length}</span>
      </div>
      <div className="space-y-3">
        {documents.map((doc) => (
          <div key={doc.id} className="rounded-2xl border border-ink/10 bg-canvas/70 p-4">
            <div className="font-medium">{doc.filename}</div>
            <div className="mt-1 text-xs text-ink/65">
              {doc.pages} pages • {new Date(doc.upload_time).toLocaleString()}
            </div>
            <div className="mt-2 text-xs uppercase tracking-[0.2em] text-accent">{doc.status}</div>
            <div className="mt-3 flex gap-2">
              <button className="rounded-full border border-ink/10 px-3 py-1 text-xs">Summarise</button>
              <button className="rounded-full border border-ink/10 px-3 py-1 text-xs">Key Insights</button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
