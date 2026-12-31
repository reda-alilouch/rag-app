import { FileText, Image, Plus } from "lucide-react";
import Button from "../../components/ui/Button";
import { useState } from "react";

export default function MoreOptions() {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <div className="relative">
      <Button
        onClick={() => setIsOpen(!isOpen)}
        className="rounded-full p-2 hover:bg-gray-200"
      >
        <Plus size={22} />
      </Button>

      {/* Menu */}
      {isOpen && (
        <div className="absolute top-full left-0 mb-2 w-48 rounded-xl border bg-white p-2 shadow-lg">
          <Button className="flex w-full items-center gap-3 rounded-lg p-2 hover:bg-gray-100">
            <FileText size={18} />
            Ajouter un fichier
          </Button>

          <Button className="flex w-full items-center gap-3 rounded-lg p-2 hover:bg-gray-100">
            <Image size={18} />
            Ajouter une image
          </Button>
        </div>
      )}
    </div>
  );
}
