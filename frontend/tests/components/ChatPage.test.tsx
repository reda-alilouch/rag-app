import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, it, vi } from "vitest";
import ChatPage from "@/features/chat/ChatPage";
import { sendChat } from "@/services/chat.service";
import type { ChatResponse } from "@/types/chat.types";
import {
  backendError,
  chatResponse,
  pdfFile,
  txtFile,
  wrapper,
} from "../helpers";

vi.mock("@/services/chat.service", () => ({ sendChat: vi.fn() }));
const sendChatMock = vi.mocked(sendChat);

beforeEach(() => {
  sendChatMock.mockReset();
});

function setup() {
  const { container } = render(<ChatPage />, { wrapper });
  return {
    user: userEvent.setup(),
    fileInput: container.querySelector<HTMLInputElement>("input[type=file]")!,
    textarea: screen.getByRole<HTMLTextAreaElement>("textbox"),
    submit: screen.getByRole<HTMLButtonElement>("button", { name: "Envoyer" }),
  };
}

describe("ChatPage", () => {
  it("envoie, affiche le chargement puis la réponse, et vide le formulaire", async () => {
    let respond!: (value: ChatResponse) => void;
    sendChatMock.mockReturnValue(
      new Promise((resolve) => {
        respond = resolve;
      }),
    );
    const { user, fileInput, textarea, submit } = setup();

    await user.upload(fileInput, txtFile);
    await user.type(textarea, "Combien de temps ?");
    await user.click(submit);

    await screen.findByText("Génération de la réponse");
    expect(submit.disabled).toBe(true);
    expect(sendChatMock).toHaveBeenCalledExactlyOnceWith(
      txtFile,
      "Combien de temps ?",
    );

    respond(chatResponse);

    await screen.findByText("90 minutes");
    expect(screen.queryByText("Génération de la réponse")).toBeNull();
    await waitFor(() => expect(textarea.value).toBe(""));
    expect(screen.queryByText("recette.txt")).toBeNull();
    expect(submit.disabled).toBe(false);
  });

  it("demande un fichier, puis une question", async () => {
    const { user, fileInput, textarea, submit } = setup();

    await user.type(textarea, "Combien ?");
    await user.click(submit);
    await screen.findByText("Veuillez ajouter un fichier.");
    expect(textarea.value).toBe("Combien ?");

    await user.clear(textarea);
    await user.upload(fileInput, txtFile);
    await user.click(submit);
    await screen.findByText("Veuillez saisir une question.");

    expect(sendChatMock).not.toHaveBeenCalled();
  });

  it("garde la saisie après une erreur et permet de réessayer", async () => {
    sendChatMock.mockRejectedValueOnce(backendError("processing failed"));
    sendChatMock.mockResolvedValueOnce(chatResponse);
    const { user, fileInput, textarea, submit } = setup();

    await user.upload(fileInput, txtFile);
    await user.type(textarea, "Combien ?");
    await user.click(submit);

    await screen.findByText("Impossible de lire du texte dans ce fichier.");
    expect(textarea.value).toBe("Combien ?");
    screen.getByText("recette.txt");

    await user.click(submit);

    await screen.findByText("90 minutes");
    expect(
      screen.queryByText("Impossible de lire du texte dans ce fichier."),
    ).toBeNull();
  });

  it("remplace ou supprime le fichier choisi", async () => {
    const { user, fileInput } = setup();

    await user.upload(fileInput, txtFile);
    await user.upload(fileInput, pdfFile);
    expect(screen.queryByText("recette.txt")).toBeNull();

    await user.click(
      screen.getByRole("button", { name: "Supprimer contrat.pdf" }),
    );
    expect(screen.queryByText("contrat.pdf")).toBeNull();
  });

  it("Entrée envoie la question, une seule fois pendant l'attente", async () => {
    sendChatMock.mockReturnValue(new Promise(() => {}));
    const { user, fileInput, textarea } = setup();

    await user.upload(fileInput, txtFile);
    await user.type(textarea, "Combien ?{Enter}");
    await screen.findByText("Génération de la réponse");
    await user.type(textarea, "{Enter}");

    expect(sendChatMock).toHaveBeenCalledExactlyOnceWith(txtFile, "Combien ?");
  });

  it("le bouton + n'envoie pas le formulaire", async () => {
    const { user } = setup();

    await user.click(screen.getByRole("button", { name: "Plus d'options" }));

    expect(screen.queryByText("Veuillez ajouter un fichier.")).toBeNull();
  });
});
