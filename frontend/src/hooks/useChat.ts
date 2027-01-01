import { useMutation } from "@tanstack/react-query";
import { isAxiosError } from "axios";

import { sendChat } from "@/services/chat.service";
import type { ChatRequest, ChatResponse } from "@/types/chat.types";

// Messages du backend (ResponseEnum.py) traduits pour l'utilisateur
const ERROR_MESSAGES: Record<string, string> = {
  "File type not allowed.":
    "Type de fichier refusé : utilisez un PDF ou un TXT.",
  "File size exceeds the maximum limit.": "Le fichier est trop volumineux.",
  "processing failed": "Impossible de lire du texte dans ce fichier.",
  "question is empty": "Veuillez saisir une question.",
};

function getErrorMessage(error: unknown) {
  if (isAxiosError(error) && !error.response) {
    return "Le serveur ne répond pas.";
  }

  const signal = isAxiosError(error) ? error.response?.data?.error : undefined;
  return ERROR_MESSAGES[signal] ?? "Une erreur est survenue, réessayez.";
}

export function useChat() {
  return useMutation<ChatResponse, Error, ChatRequest>({
    mutationFn: async ({ question, file }) => {
      if (!file) {
        throw new Error("Veuillez ajouter un fichier.");
      }

      if (!question.trim()) {
        throw new Error("Veuillez saisir une question.");
      }

      try {
        return await sendChat(file, question);
      } catch (error) {
        throw new Error(getErrorMessage(error));
      }
    },
  });
}
