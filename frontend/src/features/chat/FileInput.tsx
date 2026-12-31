"use client";

import { File, X } from "lucide-react";

interface FileInputProps {
  value: File[];
  onRemove: (index: number) => void;
}

export default function FileInput({
  value,
  onRemove,
}: FileInputProps) {
  
  return (
    <div className="flex flex-wrap gap-2 p-2">
      {value.map((file, index) => (
        <div
          key={`${file.name}-${index}`}
          className="flex items-center gap-2 rounded-xl border p-2"
        >
          <File size={20} />

          <span className="max-w-32 truncate text-sm">
            {file.name}
          </span>

          <button
            type="button"
            onClick={() => onRemove(index)}
            aria-label={`Supprimer ${file.name}`}
          >
            <X size={16} />
          </button>
        </div>
      ))}
    </div>
  );
}