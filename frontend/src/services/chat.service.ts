import api from "@/lib/axios";

// Upload d'un fichier
export async function uploadFile(id: string, formData: FormData) {
  const response = await api.post(`data/upload/${id}`, formData);
  return response.data;
}

// Traitement et extraction du texte
export async function processFile(id: string) {
  const response = await api.post(`data/process/${id}`);
  return response.data;
}

// Insertion des vecteurs dans l'index
export async function pushIndex(id: string) {
  const response = await api.post(`nlp/index/push/${id}`);
  return response.data;
}

// Récupération des informations de l'index
export async function getIndexInfo(id: string) {
  const response = await api.get(`nlp/index/info/${id}`);
  return response.data;
}

// Recherche des passages pertinents
export async function searchIndex(id: string, question: string) {
  const response = await api.post(`nlp/index/search/${id}`, {
    query: question,
  });
  return response.data;
}

// Génération de la réponse
export async function generateAnswer(id: string, question: string) {
  const response = await api.post(`nlp/index/answer/${id}`, {
    question: question,
  });
  return response.data;
}