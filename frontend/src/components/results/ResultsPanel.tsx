"use client";

import { useState } from "react";
import { BarChart3, ChevronDown, Sparkles } from "lucide-react";

import AnimatedContent from "@/components/AnimatedContent";
import { HumanizerBreakdown } from "@/components/results/HumanizerBreakdown";
import { MetricsGrid } from "@/components/results/MetricsGrid";
import { ScoreDisplay } from "@/components/results/ScoreDisplay";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import type { AnalysisMode, AnalyzerStatus, DetectionResult, FileDetectionResult } from "@/types/detection";
import { cn } from "@/lib/utils";

interface ResultsPanelProps {
  mode: AnalysisMode;
  status: AnalyzerStatus;
  result: DetectionResult | FileDetectionResult | null;
}

function isFileResult(
  result: DetectionResult | FileDetectionResult,
): result is FileDetectionResult {
  return "filename" in result;
}

function ResultsSkeleton() {
  return (
    <div className="space-y-4">
      <Skeleton className="mx-auto size-36 rounded-full" />
      <Skeleton className="h-24 w-full rounded-xl" />
      <Skeleton className="h-24 w-full rounded-xl" />
    </div>
  );
}

function IdleState() {
  return (
    <div className="flex flex-col items-center justify-center gap-4 py-12 text-center">
      <div className="flex size-14 items-center justify-center rounded-2xl border border-border/60 bg-muted/30">
        <BarChart3 className="size-6 text-muted-foreground" />
      </div>
      <div>
        <p className="font-heading text-base font-medium text-foreground">
          Awaiting analysis
        </p>
        <p className="mt-2 max-w-[260px] text-sm leading-relaxed text-muted-foreground">
          Paste text or upload a file to see AI likelihood, pattern breakdown, and
          confidence here.
        </p>
      </div>
    </div>
  );
}

function ScoreBreakdownSection({ result }: { result: DetectionResult }) {
  const [open, setOpen] = useState(false);
  const { score_breakdown: breakdown } = result;

  return (
    <div className="rounded-lg border border-border/50 bg-muted/20">
      <button
        type="button"
        onClick={() => setOpen((value) => !value)}
        className="flex w-full items-center justify-between px-3 py-2 text-left text-xs font-medium text-muted-foreground hover:text-foreground"
      >
        How is this scored?
        <ChevronDown className={cn("size-4 transition-transform", open && "rotate-180")} />
      </button>
      {open && (
        <div className="space-y-2 border-t border-border/40 px-3 py-2 text-xs text-muted-foreground">
          <div className="flex justify-between">
            <span>Classifier ({breakdown.classifier_aggregation ?? "p90"} chunks)</span>
            <span className="font-mono">{breakdown.classifier}%</span>
          </div>
          {breakdown.classifier_primary != null && (
            <div className="flex justify-between pl-2 text-[11px]">
              <span>Primary detector</span>
              <span className="font-mono">{breakdown.classifier_primary}%</span>
            </div>
          )}
          {breakdown.classifier_secondary != null && (
            <div className="flex justify-between pl-2 text-[11px]">
              <span>Secondary detector</span>
              <span className="font-mono">{breakdown.classifier_secondary}%</span>
            </div>
          )}
          <div className="flex justify-between">
            <span>Cross-model signal</span>
            <span className="font-mono">{breakdown.perplexity}%</span>
          </div>
          <div className="flex justify-between">
            <span>Burstiness signal</span>
            <span className="font-mono">{breakdown.burstiness}%</span>
          </div>
          <div className="flex justify-between">
            <span>Humanizer signal</span>
            <span className="font-mono">{breakdown.humanizer}%</span>
          </div>
          <div className="mt-2 border-t border-border/30 pt-2">
            Weights: classifier {(breakdown.weights.classifier * 100).toFixed(0)}% ·
            cross-model {(breakdown.weights.perplexity * 100).toFixed(0)}% · burstiness{" "}
            {(breakdown.weights.burstiness * 100).toFixed(0)}% · humanizer{" "}
            {(breakdown.weights.humanizer * 100).toFixed(0)}%
          </div>
        </div>
      )}
    </div>
  );
}

export function ResultsPanel({ mode, status, result }: ResultsPanelProps) {
  return (
    <Card className="sticky top-6 h-fit border-border/60 bg-card/80 backdrop-blur-xl lg:min-h-[520px]">
      <CardHeader>
        <CardTitle className="font-heading text-lg">Analysis</CardTitle>
        <CardDescription>
          {mode === "text"
            ? "Live metrics from your pasted text"
            : "Live metrics from your uploaded document"}
        </CardDescription>
      </CardHeader>

      <CardContent>
        {status === "scanning" && <ResultsSkeleton />}

        {status !== "scanning" && !result && <IdleState />}

        {result && status !== "scanning" && (
          <AnimatedContent
            distance={24}
            duration={0.6}
            threshold={0.95}
            className="space-y-5"
          >
            {isFileResult(result) && (
              <div className="flex flex-wrap items-center gap-2">
                <Badge variant="secondary">{result.filename}</Badge>
                <Badge variant="outline">{result.file_type.toUpperCase()}</Badge>
              </div>
            )}

            <div className="rounded-xl border border-border/50 bg-background/40 p-4">
              <ScoreDisplay score={result.ai_likelihood} confidence={result.confidence} />
            </div>

            <MetricsGrid result={result} />

            <HumanizerBreakdown
              summary={result.humanizer_summary}
              flaggedSentenceCount={result.humanizer_flags.length}
            />

            <ScoreBreakdownSection result={result} />

            {isFileResult(result) && result.extracted_preview && (
              <div className="rounded-lg border border-border/50 bg-muted/20 p-3">
                <div className="mb-2 flex items-center gap-2 text-xs uppercase tracking-wide text-muted-foreground">
                  <Sparkles className="size-3.5" />
                  Extract preview
                </div>
                <p className="text-xs leading-relaxed text-muted-foreground">
                  {result.extracted_preview}
                </p>
              </div>
            )}
          </AnimatedContent>
        )}
      </CardContent>
    </Card>
  );
}
