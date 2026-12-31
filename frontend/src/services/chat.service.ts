import api from "@/lib/axios";
import { ChatRequest } from "@/types/file";

// Upload d'un fichier
export async function uploadFile(id: string, chatRequest: ChatRequest) {
  api.post(`/data/upload/${id}`);
}

// Traitement et extraction du texte
export async function processFile() {}

// Insertion des vecteurs dans l'index
export async function pushIndex() {}

// Récupération des informations de l'index
export async function getIndexInfo() {}

// Recherche des passages pertinents
export async function searchIndex() {}

// Génération de la réponse
export async function generateAnswer() {}
