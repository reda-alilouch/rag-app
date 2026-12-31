export default function Button({
  children,
  onClick,
  className,
  type,
  ...props
}: {
  children: React.ReactNode;
  onClick?: () => void;
  className: string;
  type: any;
}) {
  return (
    <button type={type} onClick={onClick} className={className}>
      {children}
    </button>
  );
}
