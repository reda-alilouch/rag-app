// Question et fichier envoyés par l'utilisateur
export interface ChatRequest {
  question: string;
  file: File | null;
}

// Passage du fichier utilisé pour générer la réponse
export interface ChatSource {
  text: string;
  score: number;
}

// Réponse générée par le backend
export interface ChatResponse {
  project_id: number;
  answer: string;
  sources: ChatSource[];
}
