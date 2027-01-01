"use client";

import Input from "@/components/ui/Input";

interface ChatInputProps {
  value: string;
  onChange: (value: string) => void;
  onEnter: () => void;
  onFileSelected: (file: File) => void;
}

export default function ChatInput({
  value,
  onChange,
  onEnter,
  onFileSelected,
}: ChatInputProps) {
  const handlePaste = (e: React.ClipboardEvent<HTMLTextAreaElement>) => {
    const pastedFile = e.clipboardData.files[0];

    if (pastedFile) {
      onFileSelected(pastedFile);
    }
  };

  return (
    <Input
      value={value}
      onChange={onChange}
      onEnter={onEnter}
      onPaste={handlePaste}
      placeholder="Posez votre question..."
    />
  );
}
