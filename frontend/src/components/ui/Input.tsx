"use client";

import { useEffect, useRef } from "react";

interface InputProps extends Omit<
  React.ComponentProps<"textarea">,
  "value" | "onChange" | "ref"
> {
  value: string;
  onChange: (value: string) => void;
  // Appelé avec la touche Entrée (Maj+Entrée va à la ligne)
  onEnter?: () => void;
  maxHeight?: number;
}

export default function Input({
  value,
  onChange,
  onEnter,
  maxHeight = 160,
  className = "",
  onKeyDown,
  ...props
}: InputProps) {
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  // Adapte la hauteur au texte, aussi quand il est vidé
  useEffect(() => {
    const textarea = textareaRef.current;

    if (textarea) {
      textarea.style.height = "auto";
      textarea.style.height = `${Math.min(textarea.scrollHeight, maxHeight)}px`;
    }
  }, [value, maxHeight]);

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    onKeyDown?.(e);

    // isComposing : Entrée valide un mot en cours de saisie (chinois, japonais...)
    if (
      onEnter &&
      e.key === "Enter" &&
      !e.shiftKey &&
      !e.nativeEvent.isComposing
    ) {
      e.preventDefault();
      onEnter();
    }
  };

  return (
    <textarea
      ref={textareaRef}
      rows={1}
      {...props}
      value={value}
      onChange={(e) => onChange(e.target.value)}
      onKeyDown={handleKeyDown}
      className={`w-full resize-none overflow-y-auto outline-none ${className}`}
    />
  );
}
