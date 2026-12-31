"use client";

export default function FilePicker() {
  return (
    <>
      <input
        type="file"
        accept=".pdf,image/png,image/jpeg,image/webp"
        multiple
        className="max-w-64 h-full border"
        hidden
      />
    </>
  );
}
