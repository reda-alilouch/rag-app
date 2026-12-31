"use client";

import { useRef, useState } from "react";

interface ChatInputProps {
  value: string;
  onChange: (value: string) => void;
  onFilesSelected: (files: File[]) => void;
}

export default function ChatInput({
  value,
  onChange,
  onFilesSelected,
}: ChatInputProps) {
  const [text, setText] = useState("");
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleChange = (value: string) => {
    setText(value);

    const textarea = textareaRef.current;

    if (textarea) {
      textarea.style.height = "auto";
      textarea.style.height = `${Math.min(textarea.scrollHeight, 160)}px`;
    }
  };

  const handlePaste = (e: React.ClipboardEvent<HTMLTextAreaElement>) => {
    const pastedFiles = Array.from(e.clipboardData.items)
      .filter((item) => item.kind === "file")
      .map((item) => item.getAsFile())
      .filter((file): file is File => file !== null);

    if (pastedFiles.length > 0) {
      onFilesSelected(pastedFiles);
    }
  };

  return (
    <textarea
      ref={textareaRef}
      value={text}
      onChange={(e) => handleChange(e.target.value)}
      onPaste={handlePaste}
      rows={1}
      placeholder="Posez votre question..."
      className="w-full resize-none overflow-y-auto outline-none"
      style={{ maxHeight: "160px" }}
    />
  );
}
