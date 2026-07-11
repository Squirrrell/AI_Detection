"use client";

import { AlertTriangle } from "lucide-react";

import { AnalyzeToolbar } from "@/components/layout/AnalyzeToolbar";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Card, CardContent } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { countWords, cn } from "@/lib/utils";
import type { DetectionResult } from "@/types/detection";
import { HighlightedSentences } from "@/components/HighlightedSentences";

interface TextModePanelProps {
  text: string;
  onChange: (text: string) => void;
  minWords: number;
  isLocked: boolean;
  isScanning: boolean;
  onAnalyze: () => void;
  canAnalyze: boolean;
  result: DetectionResult | null;
  error: string | null;
  onReset: () => void;
}

export function TextModePanel({
  text,
  onChange,
  minWords,
  isLocked,
  isScanning,
  onAnalyze,
  canAnalyze,
  result,
  error,
  onReset,
}: TextModePanelProps) {
  const wordCount = countWords(text);
  const wordsRemaining = Math.max(0, minWords - wordCount);

  const metaTone =
    result || wordsRemaining === 0
      ? "success"
      : wordCount > 0
        ? "warning"
        : "default";

  const meta = result ? (
    <>
      {result.word_count} words analyzed in{" "}
      <span className="font-mono">{result.processing_ms}ms</span>
    </>
  ) : wordsRemaining > 0 ? (
    <>
      {wordCount} words · {wordsRemaining} more required
    </>
  ) : (
    <>{wordCount} words · ready to analyze</>
  );

  return (
    <div className="flex h-full flex-col gap-4">
      <Card
        className={cn(
          "flex min-h-[420px] flex-1 flex-col border-border/60 bg-card/70 backdrop-blur-xl",
          !isLocked && wordsRemaining > 0 && wordCount > 0 && "ring-1 ring-amber-500/30",
        )}
      >
        <CardContent className="flex min-h-[420px] flex-1 flex-col p-0">
          {result ? (
            <HighlightedSentences sentences={result.sentences} />
          ) : (
            <Textarea
              value={text}
              onChange={(e) => onChange(e.target.value)}
              disabled={isLocked}
              placeholder="Paste your text here for analysis (minimum 150 words)..."
              className={cn(
                "min-h-[420px] flex-1 resize-none rounded-xl border-0 bg-transparent px-5 py-5",
                "text-base leading-relaxed shadow-none focus-visible:ring-0",
                "disabled:cursor-not-allowed disabled:opacity-70",
              )}
            />
          )}
        </CardContent>
      </Card>

      <AnalyzeToolbar
        meta={meta}
        metaTone={metaTone}
        canAnalyze={canAnalyze}
        isScanning={isScanning}
        hasResult={Boolean(result)}
        onAnalyze={onAnalyze}
        onReset={onReset}
      />

      {error && (
        <Alert variant="destructive">
          <AlertTriangle className="size-4" />
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      )}
    </div>
  );
}
