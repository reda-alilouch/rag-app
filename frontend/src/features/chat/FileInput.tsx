"use client";

import { File as FileIcon, X } from "lucide-react";

interface FileInputProps {
  value: File | null;
  onRemove: () => void;
}

export default function FileInput({ value, onRemove }: FileInputProps) {
  if (!value) return null;

  return (
    <div className="flex p-2">
      <div className="flex items-center gap-2 rounded-xl border p-2">
        <FileIcon size={20} />

        <span className="max-w-32 truncate text-sm">{value.name}</span>

        <button
          type="button"
          onClick={onRemove}
          aria-label={`Supprimer ${value.name}`}
        >
          <X size={16} />
        </button>
      </div>
    </div>
  );
}
