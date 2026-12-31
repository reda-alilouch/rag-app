// Question envoyée par l'utilisateur
export interface ChatRequest {
  question: string;
  files: File[];
}

// Informations d'un fichier
export interface ChatFile {
  id: number;
  filename: string;
  content_type: string;
  size: number;
}

// Source utilisée pour générer la réponse
export interface ChatSource {
  document_id: number;
  filename: string;
  page: number;
  score: number;
}

// Réponse générée par le backend
export interface ChatResponse {
  answer: string;
  sources: ChatSource[];
}