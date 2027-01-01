import type { InternalAxiosRequestConfig } from "axios";
import { afterEach, describe, expect, it } from "vitest";
import api from "@/lib/axios";
import { sendChat } from "@/services/chat.service";
import { chatResponse, txtFile } from "../helpers";

const realAdapter = api.defaults.adapter;
afterEach(() => {
  api.defaults.adapter = realAdapter;
});

describe("sendChat", () => {
  it("envoie le fichier et la question en un seul appel", async () => {
    const requests: InternalAxiosRequestConfig[] = [];
    api.defaults.adapter = async (config) => {
      requests.push(config);
      return {
        data: chatResponse,
        status: 200,
        statusText: "OK",
        headers: {},
        config,
      };
    };

    const result = await sendChat(txtFile, "Combien de temps ?");

    expect(result).toEqual(chatResponse);
    expect(requests).toHaveLength(1);
    expect(requests[0].method).toBe("post");
    // "chat/" sans slash au début : s'ajoute à NEXT_PUBLIC_API_URL
    expect(requests[0].url).toBe("chat/");

    const formData = requests[0].data as FormData;
    expect([...formData.keys()]).toEqual(["file", "question"]);
    expect((formData.get("file") as File).name).toBe("recette.txt");
    expect(formData.get("question")).toBe("Combien de temps ?");
  });

  it("transmet l'erreur si l'appel échoue", async () => {
    api.defaults.adapter = () => Promise.reject(new Error("panne"));

    await expect(sendChat(txtFile, "a")).rejects.toThrow("panne");
  });
});
