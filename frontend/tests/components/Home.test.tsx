import { render, screen } from "@testing-library/react";
import { expect, it, vi } from "vitest";
import Home from "@/app/page";
import QueryProvider from "@/lib/QueryProvider";
import StoreProvider from "@/lib/StoreProvider";

it("la page d'accueil affiche le chat", () => {
  // page.tsx lit tout le store et l'écrit dans la console
  vi.spyOn(console, "log").mockImplementation(() => {});
  vi.spyOn(console, "warn").mockImplementation(() => {});

  render(
    <StoreProvider>
      <QueryProvider>
        <Home />
      </QueryProvider>
    </StoreProvider>,
  );

  expect(screen.getByPlaceholderText("Posez votre question...")).toBeTruthy();
  expect(screen.getByRole("button", { name: "Envoyer" })).toBeTruthy();
});
