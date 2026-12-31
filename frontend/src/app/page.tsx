"use client";
import InputPanel from "@/components/ InputPanel";
import OutputAnswer from "@/features/chat/OutputAnswer";
import { useSelector } from "react-redux";

export default function Home() {
  const m = useSelector((state) => state);
  console.log(m);

  return (
    <div className="h-full w-full">
      <InputPanel />
      <OutputAnswer />
    </div>
  );
}
