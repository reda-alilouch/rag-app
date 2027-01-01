import { readFileSync } from "node:fs";
import { act, renderHook, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";
import { useChat } from "@/hooks/useChat";
import { sendChat } from "@/services/chat.service";
import type { ChatRequest } from "@/types/chat.types";
import {
  backendError,
  chatResponse,
  networkError,
  txtFile,
  wrapper,
} from "../helpers";

vi.mock("@/services/chat.service", () => ({ sendChat: vi.fn() }));
const sendChatMock = vi.mocked(sendChat);

beforeEach(() => {
  sendChatMock.mockReset();
});

async function runChat(request: ChatRequest) {
  const { result } = renderHook(() => useChat(), { wrapper });
  act(() => result.current.mutate(request));
  await waitFor(() =>
    expect(result.current.isSuccess || result.current.isError).toBe(true),
  );
  return result.current;
}

describe("useChat", () => {
  it("renvoie la réponse du backend", async () => {
    sendChatMock.mockResolvedValue(chatResponse);

    const chat = await runChat({ question: "Combien ?", file: txtFile });

    expect(chat.data).toEqual(chatResponse);
    expect(sendChatMock).toHaveBeenCalledExactlyOnceWith(txtFile, "Combien ?");
  });

  it.each([
    [{ question: "Combien ?", file: null }, "Veuillez ajouter un fichier."],
    [{ question: "", file: txtFile }, "Veuillez saisir une question."],
    [{ question: "   ", file: txtFile }, "Veuillez saisir une question."],
  ])(
    "refuse une demande incomplète sans appeler le backend",
    async (request, message) => {
      const chat = await runChat(request);

      expect(chat.error?.message).toBe(message);
      expect(sendChatMock).not.toHaveBeenCalled();
    },
  );

  // Les textes viennent du backend : si l'un change, ce test échoue
  const backendEnum = readFileSync(
    "../backend/src/enums/ResponseEnum.py",
    "utf-8",
  );
  const signal = (name: string) =>
    backendEnum.match(new RegExp(`\\b${name} = "(.+)"`))?.[1] ?? "introuvable";

  it.each([
    [
      "FILE_TYPE_NOT_SUPPORTED",
      "Type de fichier refusé : utilisez un PDF ou un TXT.",
    ],
    ["FILE_SIZE_EXCEEDS_LIMIT", "Le fichier est trop volumineux."],
    ["PROCESSING_FAILED", "Impossible de lire du texte dans ce fichier."],
    ["QUESTION_EMPTY", "Veuillez saisir une question."],
    ["RAG_ANSWER_ERROR", "Une erreur est survenue, réessayez."],
  ])("traduit l'erreur %s", async (name, message) => {
    expect(signal(name)).not.toBe("introuvable");
    sendChatMock.mockRejectedValue(backendError(signal(name)));

    const chat = await runChat({ question: "a", file: txtFile });

    expect(chat.error?.message).toBe(message);
  });

  it("signale un backend arrêté", async () => {
    sendChatMock.mockRejectedValue(networkError());

    const chat = await runChat({ question: "a", file: txtFile });

    expect(chat.error?.message).toBe("Le serveur ne répond pas.");
  });

  it("affiche un message général pour une erreur inconnue", async () => {
    sendChatMock.mockRejectedValue(new Error("détail technique"));

    const chat = await runChat({ question: "a", file: txtFile });

    expect(chat.error?.message).toBe("Une erreur est survenue, réessayez.");
  });
});
