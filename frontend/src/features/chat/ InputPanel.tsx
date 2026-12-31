"use client";

import { useState } from "react";
import { ArrowUp } from "lucide-react";

import ChatInput from "./ChatInput";
import Button from "@/components/ui/Button";
import MoreOptions from "./MoreOptions";
import FileInput from "@/features/chat/FileInput";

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
    console.log(files);
  };

  return (
    <div className="m-auto h-full w-2xl">
      <form
        onSubmit={handleSubmit}
        className="rounded-3xl border border-gray-300 bg-white p-3 shadow-sm"
      >
        <div className="flex items-center justify-between gap-2">
          <MoreOptions />

          <div className="w-full">
            <FileInput
              value={files}
              onRemove={(index) =>
                setFiles((previousFiles) =>
                  previousFiles.filter((_, i) => i !== index),
                )
              }
            />

            <ChatInput
              value={question}
              onChange={setQuestion}
              onFilesSelected={(newFiles) =>
                setFiles((previousFiles) => [...previousFiles, ...newFiles])
              }
            />
          </div>

          <Button
            type="submit"
            disabled={isLoading}
            className="rounded-full p-2 hover:bg-gray-200"
          >
            <ArrowUp size={20} />
          </Button>
        </div>
      </form>
    </div>
  );
}
