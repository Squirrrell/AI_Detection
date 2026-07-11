export type HighlightType = "ai" | "humanized" | "none";

export type HumanizerCategory =
  | "content"
  | "language"
  | "style"
  | "communication"
  | "filler";

export interface SentenceResult {
  index: number;
  text: string;
  ai_probability: number;
  perplexity: number;
  flags: string[];
  pattern_ids: string[];
  highlight: HighlightType;
}

export interface MetricDetail {
  score: number;
  label: "low" | "medium" | "high";
  interpretation: string;
}

export interface HumanizerPatternSummary {
  pattern_id: string;
  pattern_number: number;
  name: string;
  category: HumanizerCategory;
  count: number;
}

export interface ScoreBreakdown {
  classifier: number;
  classifier_primary?: number | null;
  classifier_secondary?: number | null;
  classifier_aggregation?: string;
  perplexity: number;
  burstiness: number;
  humanizer: number;
  weights: Record<string, number>;
}

export interface ConfidenceDetail {
  level: "low" | "medium" | "high";
  label: string;
  signal_spread: number;
  disclaimer: string;
}

export interface DetectionResult {
  ai_likelihood: number;
  perplexity: MetricDetail;
  burstiness: MetricDetail;
  humanizer_flags: number[];
  humanizer_summary: HumanizerPatternSummary[];
  score_breakdown: ScoreBreakdown;
  confidence: ConfidenceDetail;
  sentences: SentenceResult[];
  word_count: number;
  processing_ms: number;
}

export interface FileDetectionResult extends DetectionResult {
  filename: string;
  file_type: string;
  extracted_preview: string;
}

export type VisualState = "idle" | "scanning" | "results";

export type AnalyzerStatus = "idle" | "scanning" | "results" | "error";

export type AnalysisMode = "text" | "files";

export const HUMANIZER_CATEGORY_LABELS: Record<HumanizerCategory, string> = {
  content: "Content",
  language: "Language",
  style: "Style",
  communication: "Communication",
  filler: "Filler & hedging",
};
