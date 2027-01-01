interface OutputAnswerProps {
  answer: string;
  loading: boolean;
  error: string | null;
}

export default function OutputAnswer({
  answer,
  loading,
  error,
}: OutputAnswerProps) {
  return (
    <div className="mx-auto w-full max-w-3xl flex-1 overflow-y-auto p-4">
      {loading && <p>Génération de la réponse...</p>}

      {error && <p className="text-red-500">{error}</p>}

      {answer && <p className="whitespace-pre-wrap">{answer}</p>}
    </div>
  );
}
