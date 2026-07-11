import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function countWords(text: string): number {
  const trimmed = text.trim();
  if (!trimmed) return 0;
  return trimmed.split(/\s+/).filter(Boolean).length;
}

export function formatFlag(flag: string): string {
  return flag.replace(/_/g, " ");
}

export function toErrorMessage(error: unknown, fallback: string): string {
  if (error instanceof Error && error.message) {
    if (error.message === "Failed to fetch") {
      return "Cannot reach the backend. Make sure it is running on port 8000 and restart the frontend dev server.";
    }
    return error.message;
  }
  if (typeof error === "string") return error;
  return fallback;
}

export function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function scoreColor(score: number): string {
  if (score < 40) return "#34d399";
  if (score < 70) return "#fbbf24";
  return "#f87171";
}
