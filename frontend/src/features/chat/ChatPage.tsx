"use client";

import InputPanel from "./InputPanel";
import OutputAnswer from "./OutputAnswer";
import { useChat } from "@/hooks/useChat";

export default function ChatPage() {
  const chat = useChat();

  return (
    // Au centre au départ, puis en bas dès qu'une question est envoyée
    <div
      className={`flex min-h-0 flex-1 flex-col ${chat.isIdle ? "justify-center" : ""}`}
    >
      {!chat.isIdle && (
        <OutputAnswer
          answer={chat.data?.answer ?? ""}
          loading={chat.isPending}
          error={chat.error?.message ?? null}
        />
      )}

      <InputPanel onSubmit={chat.mutateAsync} isLoading={chat.isPending} />
    </div>
  );
}
