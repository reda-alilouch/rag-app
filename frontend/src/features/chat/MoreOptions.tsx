"use client";

import { useRef, useState } from "react";
import { FileText, Plus } from "lucide-react";
import Button from "@/components/ui/Button";

interface MoreOptionsProps {
  onFileSelected: (file: File) => void;
}

export default function MoreOptions({ onFileSelected }: MoreOptionsProps) {
  const [isOpen, setIsOpen] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];

    if (file) {
      onFileSelected(file);
    }

    // Permet de choisir à nouveau le même fichier
    e.target.value = "";
    setIsOpen(false);
  };

  return (
    <div className="relative">
      <input
        ref={inputRef}
        type="file"
        accept=".pdf,.txt"
        onChange={handleFileChange}
        className="hidden"
      />

      <Button
        onClick={() => setIsOpen(!isOpen)}
        aria-label="Plus d'options"
        className="rounded-full p-2 hover:bg-gray-200"
      >
        <Plus size={22} />
      </Button>

      {/* Menu */}
      {isOpen && (
        <div className="absolute bottom-full left-0 mb-2 w-48 rounded-xl border bg-white p-2 shadow-lg">
          <Button
            onClick={() => inputRef.current?.click()}
            className="flex w-full items-center gap-3 rounded-lg p-2 hover:bg-gray-100"
          >
            <FileText size={18} />
            Ajouter un fichier
          </Button>
        </div>
      )}
    </div>
  );
}
