export default function Button({
  children,
  type = "button",
  ...props
}: React.ComponentProps<"button">) {
  return (
    <button type={type} {...props}>
      {children}
    </button>
  );
}
