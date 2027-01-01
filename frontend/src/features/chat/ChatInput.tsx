"use client";

import { useEffect, useRef } from "react";

interface ChatInputProps {
  value: string;
  onChange: (value: string) => void;
  onFileSelected: (file: File) => void;
}

export default function ChatInput({
  value,
  onChange,
  onFileSelected,
}: ChatInputProps) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Adapte la hauteur au texte, aussi quand il est vidé après l'envoi
  useEffect(() => {
    const textarea = textareaRef.current;

    if (textarea) {
      textarea.style.height = "auto";
      textarea.style.height = `${Math.min(textarea.scrollHeight, 160)}px`;
    }
  }, [value]);

  const handlePaste = (e: React.ClipboardEvent<HTMLTextAreaElement>) => {
    const pastedFile = e.clipboardData.files[0];

    if (pastedFile) {
      onFileSelected(pastedFile);
    }
  };

  return (
    <textarea
      ref={textareaRef}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      onPaste={handlePaste}
      rows={1}
      placeholder="Posez votre question..."
      className="w-full resize-none overflow-y-auto outline-none"
      style={{ maxHeight: "160px" }}
    />
  );
}
