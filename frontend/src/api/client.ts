const BASE_URL = "http://localhost:8000";

export interface SituationPayload {
  date: string;
  title?: string;
  situation: string;
  context?: string;
  decision?: string;
  outcome?: string;
  category?: string;
  tags?: string[];
}

export interface Situation {
  id: string;
  date: string;
  title: string | null;
  situation: string;
  context: string | null;
  decision: string | null;
  outcome: string | null;
  category: string | null;
  tags: string[];
}

export interface QueryResult {
  answer: string;
  situations: Situation[];
}

export interface ProfileData {
  content: string;
  updated_at: string | null;
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE_URL}${path}`, options);
  if (!res.ok) {
    const err = await res.text();
    throw new Error(err || `HTTP ${res.status}`);
  }
  return res.json();
}

export const api = {
  createSituation: (data: SituationPayload) =>
    request<Situation>("/situations/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    }),

  uploadSituation: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return request<Situation>("/situations/upload", { method: "POST", body: form });
  },

  listSituations: () => request<Situation[]>("/situations/"),

  deleteSituation: (id: string) =>
    fetch(`${BASE_URL}/situations/${id}`, { method: "DELETE" }),

  query: (question: string, top_k = 5) =>
    request<QueryResult>("/query/", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question, top_k }),
    }),

  getProfile: () => request<ProfileData>("/profile/"),

  saveProfile: (content: string) =>
    request<ProfileData>("/profile/", {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content }),
    }),
};
