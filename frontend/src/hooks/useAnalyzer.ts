"use client";

import { useCallback, useState } from "react";

import { ApiError, detectText } from "@/lib/api";
import { toErrorMessage } from "@/lib/utils";
import type {
  AnalyzerStatus,
  DetectionResult,
  VisualState,
} from "@/types/detection";

const MIN_WORDS = 150;

export function useAnalyzer() {
  const [text, setText] = useState("");
  const [status, setStatus] = useState<AnalyzerStatus>("idle");
  const [result, setResult] = useState<DetectionResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  const visualState: VisualState =
    status === "scanning" ? "scanning" : status === "results" ? "results" : "idle";

  const analyze = useCallback(async () => {
    setError(null);
    setStatus("scanning");

    try {
      const data = await detectText(text);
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
  }, [text]);

  const reset = useCallback(() => {
    setText("");
    setResult(null);
    setError(null);
    setStatus("idle");
  }, []);

  return {
    text,
    setText,
    status,
    result,
    error,
    visualState,
    minWords: MIN_WORDS,
    analyze,
    reset,
    isLocked: status === "results" || status === "scanning",
  };
}
