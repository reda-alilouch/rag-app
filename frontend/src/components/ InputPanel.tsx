"use client";

import { useRef, useState } from "react";

interface InputPanelProps {
  onSubmit: (data: { files: File[]; text: string; question: string }) => void;
  loading?: boolean;
}

export default function InputPanel({
  onSubmit,
  loading = false,
}: InputPanelProps) {
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [files, setFiles] = useState<File[]>([]);
  const [text, setText] = useState("");
  const [question, setQuestion] = useState("");

  const handleFiles = (event: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFiles = Array.from(event.target.files ?? []);
    setFiles((previous) => [...previous, ...selectedFiles]);

    event.target.value = "";
  };

  const removeFile = (index: number) => {
    setFiles((previous) => previous.filter((_, i) => i !== index));
  };

  const handleSubmit = () => {
    if (loading || (!files.length && !text.trim()) || !question.trim()) {
      return;
    }

    onSubmit({ files, text, question });
  };

  return (
    <section className="w-full rounded-xl border border-gray-200 bg-white p-5 shadow-sm">
      <h2 className="mb-1 text-lg font-semibold text-gray-900">Input</h2>

      <p className="mb-5 text-sm text-gray-500">
        Ajoutez vos documents et posez votre question.
      </p>

      {/* File upload */}
      <div
        onClick={() => fileInputRef.current?.click()}
        className="cursor-pointer rounded-lg border-2 border-dashed border-gray-300 p-6 text-center transition hover:border-blue-500 hover:bg-blue-50"
      >
        <p className="font-medium text-gray-700">
          Déposez vos fichiers ou cliquez ici
        </p>
        <p className="mt-1 text-xs text-gray-500">PDF, TXT, DOCX...</p>

        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept=".pdf,.txt,.docx"
          onChange={handleFiles}
          className="hidden"
        />
      </div>

      {/* Selected files */}
      {files.length > 0 && (
        <div className="mt-4 space-y-2">
          {files.map((file, index) => (
            <div
              key={`${file.name}-${index}`}
              className="flex items-center justify-between rounded-lg bg-gray-50 p-3 text-sm"
            >
              <span className="truncate text-gray-700">{file.name}</span>

              <button
                type="button"
                onClick={() => removeFile(index)}
                className="ml-3 text-red-500 hover:text-red-700"
                aria-label={`Supprimer ${file.name}`}
              >
                Supprimer
              </button>
            </div>
          ))}
        </div>
      )}

      {/* Text input */}
      <div className="mt-5">
        <label className="mb-2 block text-sm font-medium text-gray-700">
          Texte supplémentaire
        </label>

        <textarea
          value={text}
          onChange={(event) => setText(event.target.value)}
          placeholder="Collez votre texte ici..."
          rows={4}
          className="w-full resize-y rounded-lg border border-gray-300 p-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
        />
      </div>

      {/* Question */}
      <div className="mt-5">
        <label className="mb-2 block text-sm font-medium text-gray-700">
          Votre question
        </label>

        <textarea
          value={question}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder="Que souhaitez-vous savoir ?"
          rows={3}
          className="w-full resize-y rounded-lg border border-gray-300 p-3 text-sm outline-none focus:border-blue-500 focus:ring-2 focus:ring-blue-100"
        />
      </div>

      {/* Submit */}
      <button
        type="button"
        onClick={handleSubmit}
        disabled={
          loading || (!files.length && !text.trim()) || !question.trim()
        }
        className="mt-5 w-full rounded-lg bg-blue-600 px-4 py-3 text-sm font-medium text-white transition hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {loading ? "Génération en cours..." : "Générer une réponse"}
      </button>
    </section>
  );
}
