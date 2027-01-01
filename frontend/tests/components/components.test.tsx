import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";
import Button from "@/components/ui/Button";
import ChatInput from "@/features/chat/ChatInput";
import FileInput from "@/features/chat/FileInput";
import MoreOptions from "@/features/chat/MoreOptions";
import OutputAnswer from "@/features/chat/OutputAnswer";
import { pdfFile, txtFile } from "../helpers";

describe("Button", () => {
  it("n'envoie pas le formulaire par défaut", () => {
    render(<Button>OK</Button>);

    expect(screen.getByRole("button").getAttribute("type")).toBe("button");
  });

  it("transmet type, onClick et disabled", async () => {
    const onClick = vi.fn();
    const { rerender } = render(
      <Button type="submit" onClick={onClick}>
        OK
      </Button>,
    );
    await userEvent.click(screen.getByRole("button"));
    expect(screen.getByRole("button").getAttribute("type")).toBe("submit");
    expect(onClick).toHaveBeenCalledOnce();

    rerender(
      <Button disabled onClick={onClick}>
        OK
      </Button>,
    );
    await userEvent.click(screen.getByRole("button"));
    expect(onClick).toHaveBeenCalledOnce();
  });
});

describe("ChatInput", () => {
  it("affiche la valeur et signale la saisie", async () => {
    const onChange = vi.fn();
    render(
      <ChatInput value="Bon" onChange={onChange} onFileSelected={vi.fn()} />,
    );
    const textarea = screen.getByRole<HTMLTextAreaElement>("textbox");

    expect(textarea.value).toBe("Bon");
    await userEvent.type(textarea, "j");
    expect(onChange).toHaveBeenCalledExactlyOnceWith("Bonj");
  });

  it("accepte un fichier collé, mais ignore un texte collé", () => {
    const onFileSelected = vi.fn();
    render(
      <ChatInput value="" onChange={vi.fn()} onFileSelected={onFileSelected} />,
    );
    const textarea = screen.getByRole("textbox");

    fireEvent.paste(textarea, { clipboardData: { files: [] } });
    expect(onFileSelected).not.toHaveBeenCalled();

    fireEvent.paste(textarea, { clipboardData: { files: [pdfFile] } });
    expect(onFileSelected).toHaveBeenCalledExactlyOnceWith(pdfFile);
  });
});

describe("FileInput", () => {
  it("n'affiche rien sans fichier", () => {
    const { container } = render(<FileInput value={null} onRemove={vi.fn()} />);

    expect(container.innerHTML).toBe("");
  });

  it("affiche le nom et permet de supprimer", async () => {
    const onRemove = vi.fn();
    render(<FileInput value={txtFile} onRemove={onRemove} />);

    screen.getByText("recette.txt");
    await userEvent.click(
      screen.getByRole("button", { name: "Supprimer recette.txt" }),
    );
    expect(onRemove).toHaveBeenCalledOnce();
  });
});

describe("MoreOptions", () => {
  function setup() {
    const onFileSelected = vi.fn();
    const { container } = render(
      <MoreOptions onFileSelected={onFileSelected} />,
    );
    const input =
      container.querySelector<HTMLInputElement>("input[type=file]")!;
    return { onFileSelected, input };
  }

  it("ouvre et ferme le menu", async () => {
    setup();
    const plus = screen.getByRole("button", { name: "Plus d'options" });

    expect(screen.queryByText("Ajouter un fichier")).toBeNull();
    await userEvent.click(plus);
    screen.getByText("Ajouter un fichier");
    await userEvent.click(plus);
    expect(screen.queryByText("Ajouter un fichier")).toBeNull();
  });

  it("« Ajouter un fichier » ouvre le choix du fichier", async () => {
    const { input } = setup();
    const click = vi.spyOn(input, "click");

    await userEvent.click(
      screen.getByRole("button", { name: "Plus d'options" }),
    );
    await userEvent.click(screen.getByText("Ajouter un fichier"));

    expect(click).toHaveBeenCalledOnce();
  });

  it("transmet le fichier choisi puis ferme le menu", async () => {
    const { onFileSelected, input } = setup();
    await userEvent.click(
      screen.getByRole("button", { name: "Plus d'options" }),
    );

    await userEvent.upload(input, pdfFile);

    expect(onFileSelected).toHaveBeenCalledExactlyOnceWith(pdfFile);
    expect(screen.queryByText("Ajouter un fichier")).toBeNull();
  });

  it("propose seulement les PDF et les TXT", async () => {
    const { onFileSelected, input } = setup();

    await userEvent.upload(
      input,
      new File(["a"], "photo.png", { type: "image/png" }),
    );

    expect(input.accept).toBe(".pdf,.txt");
    expect(onFileSelected).not.toHaveBeenCalled();
  });
});

describe("OutputAnswer", () => {
  it.each([
    [{ answer: "", loading: true, error: null }, "Génération de la réponse..."],
    [{ answer: "", loading: false, error: "Oups" }, "Oups"],
    [{ answer: "90 minutes", loading: false, error: null }, "90 minutes"],
  ])("affiche seulement le bon état", (props, text) => {
    const { container } = render(<OutputAnswer {...props} />);

    expect(container.textContent).toBe(text);
  });
});
