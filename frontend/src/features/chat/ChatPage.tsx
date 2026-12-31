import { useState } from "react";
import InputPanel from "../../components/ InputPanel";
import OutputAnswer from "./OutputAnswer";

export default function ChatPage() {
  const [answer, setAnswer] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  return (
    <>
      <InputPanel onSubmit={handleSubmit} />
      <OutputAnswer answer={answer} loading={loading} error={error} />
    </>
  );
}
