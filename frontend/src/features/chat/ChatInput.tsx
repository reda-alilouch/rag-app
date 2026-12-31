"use client";

import { useRef, useState } from "react";

export default function ChatInput() {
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

  const handlePaste = (event: React.ClipboardEvent<HTMLTextAreaElement>) => {
    const items = event.clipboardData.items;

    for (const item of items) {
      if (item.kind === "file") {
        const file = item.getAsFile();

        if (file) {
          console.log(file);
        }
      }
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
