"use client";

import { useState } from "react";
import { ArrowUp } from "lucide-react";
import ChatInput from "./ChatInput";
import Button from "@/components/ui/Button";
import MoreOptions from "./MoreOptions";
import FileInput from "@/features/chat/FileInput";
import { ChatRequest } from "@/types/chat.types";

interface InputPanelProps {
  onSubmit: (data: ChatRequest) => Promise<void>;
  isLoading: boolean;
}

export default function InputPanel({ onSubmit, isLoading }: InputPanelProps) {
  const [question, setQuestion] = useState("");
  const [files, setFiles] = useState<File[]>([]);

  const handleFormSubmit = async (data: ChatRequest) => {
    console.log(data);
    if (!question.trim() && files.length === 0) return;
    if (isLoading) return;

    try {
      await onSubmit({ question, files });

      setQuestion("");
      setFiles([]);
    } catch{
      console.error("error")
    }
  };

  return (
    <div className="m-auto h-full w-2xl">
      <form
        onSubmit={handleFormSubmit}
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
