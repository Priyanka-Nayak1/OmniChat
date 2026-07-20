import axios from "axios";
import { getToken } from "./auth";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const api = axios.create({
  baseURL: API_BASE,
});

api.interceptors.request.use((config) => {
  const token = getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export type AuthResponse = {
  user: { id: string; name: string; email: string };
  access_token: string;
  token_type: string;
};

export type Conversation = {
  id: string;
  title: string;
  file_type: "pdf" | "image" | "audio" | "video";
  filename: string;
  upload_status: "processing" | "ready" | "failed";
  created_at: string;
  updated_at: string;
  video_summary?: string;
  video_timestamps?: { timestamp: string; description: string }[];
  video_diarization?: { timestamp: string; speaker: string; text: string }[];
  file_url?: string;
};

export type Message = {
  id: string;
  role: "user" | "assistant";
  content: string;
  image?: string | null;
  created_at: string;
};

export const authApi = {
  signup: (data: { name: string; email: string; password: string }) =>
    api.post<AuthResponse>("/api/auth/signup", data),
  signin: (data: { email: string; password: string }) =>
    api.post<AuthResponse>("/api/auth/signin", data),
  me: () => api.get<{ id: string; name: string; email: string }>("/api/auth/me"),
};

export const conversationApi = {
  list: () => api.get<{ conversations: Conversation[] }>("/api/conversations"),
  get: (sessionId: string) => api.get<Conversation>(`/api/conversations/${sessionId}`),
};

export const uploadApi = {
  pdf: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return api.post<{ session_id: string; filename: string; file_type: string; message: string }>(
      "/api/upload/pdf",
      form,
      { headers: { "Content-Type": "multipart/form-data" } }
    );
  },
  image: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return api.post<{ session_id: string; filename: string; file_type: string; message: string }>(
      "/api/upload/image",
      form,
      { headers: { "Content-Type": "multipart/form-data" } }
    );
  },
  audio: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return api.post<{ session_id: string; filename: string; file_type: string; message: string }>(
      "/api/upload/audio",
      form,
      { headers: { "Content-Type": "multipart/form-data" } }
    );
  },
  video: (file: File) => {
    const form = new FormData();
    form.append("file", file);
    return api.post<{ session_id: string; filename: string; file_type: string; message: string }>(
      "/api/upload/video",
      form,
      { headers: { "Content-Type": "multipart/form-data" } }
    );
  },
};

export const chatApi = {
  messages: (sessionId: string) =>
    api.get<{ messages: Message[] }>(`/api/chat/${sessionId}/messages`),
  ask: (sessionId: string, data: { query: string; image?: string | null }) =>
    api.post<{ answer: string }>(`/api/chat/${sessionId}/ask`, data),
};
