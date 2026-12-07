type Props = {
  onUpload: (files: File[]) => Promise<void>;
};

export function UploadCard({ onUpload }: Props) {
  return (
    <label className="block rounded-[28px] border border-ink/10 bg-white/75 p-6 shadow-panel backdrop-blur">
      <div className="mb-2 font-display text-lg">Drop PDFs or text files</div>
      <div className="text-sm text-ink/70">Batch upload documents, trigger ingestion, and start querying the corpus.</div>
      <input
        className="mt-4 block w-full text-sm"
        type="file"
        multiple
        accept=".pdf,.txt"
        onChange={(event) => {
          const files = Array.from(event.target.files ?? []);
          if (files.length) void onUpload(files);
        }}
      />
    </label>
  );
}
