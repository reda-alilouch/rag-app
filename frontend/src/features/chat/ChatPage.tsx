"use client";

import InputPanel from "./InputPanel";
import OutputAnswer from "./OutputAnswer";
import { useChat } from "@/hooks/useChat";

export default function ChatPage() {
  const chat = useChat();

  return (
    <>
      {!chat.isIdle && (
        <OutputAnswer
          answer={chat.data?.answer ?? ""}
          loading={chat.isPending}
          error={chat.error?.message ?? null}
        />
      )}

      <InputPanel onSubmit={chat.mutateAsync} isLoading={chat.isPending} />
    </>
  );
}
