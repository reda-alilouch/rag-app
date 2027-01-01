import api from "@/lib/axios";
import type { ChatResponse } from "@/types/chat.types";

// Envoi du fichier et de la question : le backend fait tout le RAG
export async function sendChat(file: File, question: string) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("question", question);

  const response = await api.post<ChatResponse>("chat/", formData);
  return response.data;
}
