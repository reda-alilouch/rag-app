import { AxiosError, type AxiosResponse } from "axios";
import QueryProvider from "@/lib/QueryProvider";
import type { ChatResponse } from "@/types/chat.types";

export const wrapper = QueryProvider;

export const txtFile = new File(["Bonjour"], "recette.txt", {
  type: "text/plain",
});
export const pdfFile = new File(["%PDF"], "contrat.pdf", {
  type: "application/pdf",
});

export const chatResponse: ChatResponse = {
  project_id: 1,
  answer: "90 minutes",
  sources: [{ text: "La cuisson dure 90 minutes.", score: 0.9 }],
};

// Erreur renvoyée par le backend : { "error": "..." }
export function backendError(error: string, status = 400) {
  return new AxiosError("Erreur", "ERR_BAD_REQUEST", undefined, null, {
    status,
    data: { error },
  } as AxiosResponse);
}

// Requête sans réponse : backend arrêté
export function networkError() {
  return new AxiosError("Network Error", "ERR_NETWORK");
}
