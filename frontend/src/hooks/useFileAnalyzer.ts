"use client";

import { useCallback, useState } from "react";

import { ApiError, detectFile } from "@/lib/api";
import { toErrorMessage } from "@/lib/utils";
import type {
  AnalyzerStatus,
  FileDetectionResult,
  VisualState,
} from "@/types/detection";

const ALLOWED_EXTENSIONS = [".txt", ".md", ".pdf", ".docx"];

function isAllowedFile(file: File): boolean {
  const name = file.name.toLowerCase();
  return ALLOWED_EXTENSIONS.some((ext) => name.endsWith(ext));
}

export function useFileAnalyzer() {
  const [file, setFile] = useState<File | null>(null);
  const [status, setStatus] = useState<AnalyzerStatus>("idle");
  const [result, setResult] = useState<FileDetectionResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const visualState: VisualState =
    status === "scanning" ? "scanning" : status === "results" ? "results" : "idle";

  const selectFile = useCallback((nextFile: File | null) => {
    if (!nextFile) {
      setFile(null);
      return;
    }

    if (!isAllowedFile(nextFile)) {
      setError("Unsupported file type. Allowed: .txt, .md, .pdf, .docx");
      return;
    }

    setError(null);
    setResult(null);
    setStatus("idle");
    setFile(nextFile);
  }, []);

  const analyze = useCallback(async () => {
    if (!file) return;

    setError(null);
    setStatus("scanning");

    try {
      const data = await detectFile(file);
      setResult(data);
      setStatus("results");
    } catch (err) {
      setError(
        err instanceof ApiError
          ? err.message
          : toErrorMessage(err, "Analysis failed. Please try again."),
      );
      setStatus("error");
    }
  }, [file]);

  const reset = useCallback(() => {
    setFile(null);
    setResult(null);
    setError(null);
    setStatus("idle");
  }, []);

  return {
    file,
    selectFile,
    status,
    result,
    error,
    visualState,
    analyze,
    reset,
    isLocked: status === "results" || status === "scanning",
    canAnalyze: Boolean(file) && status !== "scanning" && !result,
  };
}
