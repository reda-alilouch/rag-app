"use client";

import { useState } from "react";
import { ArrowUp } from "lucide-react";

import ChatInput from "../features/chat/ChatInput";
import Button from "@/components/ui/Button";
import FilePicker from "../features/chat/FilePicker";
import MoreOptions from "../features/chat/MoreOptions";

interface InputPanelProps {
  onSubmit: (data: { question: string; files: File[] }) => Promise<void>;
}

export default function InputPanel({ onSubmit }: InputPanelProps) {
  const [question, setQuestion] = useState("");
  const [files, setFiles] = useState<File[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent<HTMLFormElement>) => {
    e.preventDefault();

    if (!question.trim() && files.length === 0) return;
    if (isLoading) return;

    setIsLoading(true);

    try {
      await onSubmit({ question, files });

      setQuestion("");
      setFiles([]);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="m-auto h-full max-w-3xl">
      <form
        onSubmit={handleSubmit}
        className="rounded-3xl border border-gray-300 bg-white p-3 shadow-sm"
      >
        <div className="flex items-center justify-between gap-2">
          <MoreOptions />

          <div className="w-full">
            <FilePicker
              onFilesSelected={(newFiles) =>
                setFiles((previousFiles) => [...previousFiles, ...newFiles])
              }
            />

            <ChatInput value={question} onChange={setQuestion} />
          </div>

          <Button type="submit" disabled={isLoading}>
            <ArrowUp size={20} />
          </Button>
        </div>
      </form>
    </div>
  );
}
