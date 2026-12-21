
import { auth } from "./firebase";

const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ?? "http://127.0.0.1:8000";

export interface Memory {
  id: string;
  title: string;
  content: string;
  created_at: string;
  updated_at: string;
}

type MemoryInput = Pick<Memory, "title" | "content">;

async function authenticatedRequest<T>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const user = auth.currentUser;

  if (!user) {
    throw new Error("You must be signed in to use this feature.");
  }

  const idToken = await user.getIdToken();

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
      Authorization: `Bearer ${idToken}`,
    },
  });

  if (response.status === 401) {
    throw new Error("Your session is no longer valid. Please sign in again.");
  }

  if (!response.ok) {
    throw new Error(`API request failed (${response.status}).`);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function getMemories(): Promise<Memory[]> {
  return authenticatedRequest<Memory[]>("/api/v1/memories");
}

export function createMemory(data: MemoryInput): Promise<Memory> {
  return authenticatedRequest<Memory>("/api/v1/memories", {
    method: "POST",
    body: JSON.stringify(data),
  });
}

export function updateMemory(
  id: string,
  data: Partial<MemoryInput>,
): Promise<Memory> {
  return authenticatedRequest<Memory>(
    `/api/v1/memories/${encodeURIComponent(id)}`,
    {
      method: "PATCH",
      body: JSON.stringify(data),
    },
  );
}

export function deleteMemory(id: string): Promise<void> {
  return authenticatedRequest<void>(
    `/api/v1/memories/${encodeURIComponent(id)}`,
    {
      method: "DELETE",
    },
  );
}
