"use client";
import ChatPage from "@/features/chat/ChatPage";
import { useSelector } from "react-redux";

export default function Home() {
  const m = useSelector((state) => state);
  console.log(m);

  return (
     <main className="flex w-full h-full flex-col"> <ChatPage /></main>
  );
}
