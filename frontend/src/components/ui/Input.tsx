interface InputProps {
  id: string;
  placeholder: string;
  type: string;
  className: string;
}

export default function Input({
  id,
  placeholder,
  type,
  className,
}: InputProps) {
  return (
    <input
      id={id}
      placeholder={placeholder}
      type={type}
      className={`${className}`}
    />
  );
}
