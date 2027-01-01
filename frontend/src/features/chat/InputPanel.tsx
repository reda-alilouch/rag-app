"use client";

import { useState } from "react";
import { ArrowUp } from "lucide-react";
import ChatInput from "./ChatInput";
import FileInput from "./FileInput";
import MoreOptions from "./MoreOptions";
import Button from "@/components/ui/Button";
import type { ChatRequest } from "@/types/chat.types";

interface InputPanelProps {
  onSubmit: (data: ChatRequest) => Promise<unknown>;
  isLoading: boolean;
}

export default function InputPanel({ onSubmit, isLoading }: InputPanelProps) {
  const [question, setQuestion] = useState("");
  const [file, setFile] = useState<File | null>(null);

  const submit = async () => {
    if (isLoading) return;

    try {
      await onSubmit({ question, file });

      setQuestion("");
      setFile(null);
    } catch {
      // L'erreur est affichée par OutputAnswer ; la saisie est conservée
    }
  };

  return (
    <div className="mx-auto w-full max-w-2xl p-4">
      <form
        onSubmit={(e) => {
          e.preventDefault();
          submit();
        }}
        className="rounded-3xl border border-gray-300 bg-white p-3 shadow-sm"
      >
        <div className="flex items-center justify-between gap-2">
          <MoreOptions onFileSelected={setFile} />

          <div className="w-full">
            <FileInput value={file} onRemove={() => setFile(null)} />

            <ChatInput
              value={question}
              onChange={setQuestion}
              onEnter={submit}
              onFileSelected={setFile}
            />
          </div>

          <Button
            type="submit"
            disabled={isLoading}
            aria-label="Envoyer"
            className="rounded-full p-2 hover:bg-gray-200 disabled:opacity-50"
          >
            <ArrowUp size={20} />
          </Button>
        </div>
      </form>
    </div>
  );
}
