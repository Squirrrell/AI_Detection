import type { DetectionResult, FileDetectionResult } from "@/types/detection";
import { toErrorMessage } from "@/lib/utils";

// Use same-origin proxy by default to avoid CORS issues in dev and on LAN.
const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "/backend-api";

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function parseJsonResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    const detail = payload.detail;
    const message =
      typeof detail === "string"
        ? detail
        : Array.isArray(detail)
          ? detail.map((d: { msg?: string }) => d.msg).join(", ")
          : `Request failed with status ${response.status}`;
    throw new ApiError(message, response.status);
  }

  return response.json();
}

export async function detectText(text: string): Promise<DetectionResult> {
  try {
    const response = await fetch(`${API_URL}/api/detect`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    });
    return parseJsonResponse<DetectionResult>(response);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError(
      toErrorMessage(error, "Network error. Is the backend running on port 8000?"),
      0,
    );
  }
}

export async function detectFile(file: File): Promise<FileDetectionResult> {
  const form = new FormData();
  form.append("file", file);

  try {
    const response = await fetch(`${API_URL}/api/detect/file`, {
      method: "POST",
      body: form,
    });
    return parseJsonResponse<FileDetectionResult>(response);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    throw new ApiError(
      toErrorMessage(error, "Network error. Is the backend running on port 8000?"),
      0,
    );
  }
}
