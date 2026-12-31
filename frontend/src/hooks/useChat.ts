import { useMutation } from "@tanstack/react-query";

import {
  uploadFile,
  processFile,
  pushIndex,
  getIndexInfo,
  searchIndex,
  generateAnswer,
} from "@/services/chat.service";

import type {
  ChatRequest,
  ChatResponse,
} from "@/types/chat.types";

export function useChat() {
  return useMutation<ChatResponse, Error, ChatRequest>({
    mutationFn: async ({ question, files }) => {
      if (files.length === 0) {
        throw new Error("Veuillez ajouter un fichier.");
      }

      if (!question.trim()) {
        throw new Error("Veuillez saisir une question.");
      }

      let documentId: string | undefined;

      // 1. Upload des fichiers
      for (const file of files) {
        const formData = new FormData();
        formData.append("file", file);

        const uploadResult = await uploadFile("20", formData);
        documentId = String(uploadResult.id);

        // 2. Traitement du fichier
        await processFile(documentId);

        // 3. Insertion des vecteurs
        await pushIndex(documentId);
      }

      if (!documentId) {
        throw new Error("Aucun document n'a été envoyé.");
      }

      // 4. Informations de l'index
      await getIndexInfo(documentId);

      // 5. Recherche des passages
      const searchResult = await searchIndex(documentId, question);

      // 6. Génération de la réponse
      const answerResult = await generateAnswer(documentId, question);

      return {
        ...answerResult,
        sources: searchResult.results,
      } as ChatResponse;
    },
  });
}