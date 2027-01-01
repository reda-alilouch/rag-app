interface LoaderProps {
  label?: string;
  className?: string;
}

// Décalage de chaque point, pour créer l'effet de vague
const DELAYS = ["0ms", "150ms", "300ms"];

export default function Loader({
  label = "Chargement",
  className = "",
}: LoaderProps) {
  return (
    <div
      role="status"
      className={`flex items-center gap-3 text-gray-500 ${className}`}
    >
      <span aria-hidden="true" className="flex gap-1">
        {DELAYS.map((delay) => (
          <span
            key={delay}
            style={{ animationDelay: delay }}
            className="size-2 animate-bounce rounded-full bg-gray-400 motion-reduce:animate-none"
          />
        ))}
      </span>

      <span>{label}</span>
    </div>
  );
}
