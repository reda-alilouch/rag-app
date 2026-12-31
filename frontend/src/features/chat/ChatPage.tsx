"use client";

import { useState } from "react";
import InputPanel from "./ InputPanel";
import OutputAnswer from "./OutputAnswer";
import type { ChatRequest } from "@/types/chat.types";
import { useChat } from "@/hooks/useChat";

export default function ChatPage() {
  const [answer, setAnswer] = useState("");
  const chat = useChat();

  const handleSubmit = async (data: ChatRequest) => {
    const result = await chat.mutateAsync(data);
    setAnswer(result.answer);
  };

  return (
    <>
      {answer ? (
        <OutputAnswer
          answer={answer}
          loading={chat.isPending}
          error={chat.error?.message ?? null}
        />
      ) : (
        <></>
      )}

      <InputPanel onSubmit={handleSubmit} isLoading={chat.isPending} />
    </>
  );
}
