"use client";

import { Shield } from "lucide-react";

import { Badge } from "@/components/ui/badge";
import type { AnalysisMode, AnalyzerStatus } from "@/types/detection";
import { cn } from "@/lib/utils";

interface AppHeaderProps {
  status: AnalyzerStatus;
  mode: AnalysisMode;
}

const STATUS_LABELS: Record<AnalyzerStatus, string> = {
  idle: "Ready",
  scanning: "Scanning",
  results: "Complete",
  error: "Error",
};

const STATUS_VARIANT: Record<
  AnalyzerStatus,
  "secondary" | "default" | "outline" | "destructive"
> = {
  idle: "secondary",
  scanning: "default",
  results: "outline",
  error: "destructive",
};

export function AppHeader({ status, mode }: AppHeaderProps) {
  return (
    <header className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
      <div className="flex items-center gap-3">
        <div className="flex size-10 items-center justify-center rounded-xl border border-border/60 bg-card/80 ring-1 ring-foreground/5">
          <Shield className="size-5 text-primary" />
        </div>
        <div>
          <h1 className="font-heading text-xl font-semibold tracking-tight text-foreground">
            AI Detect
          </h1>
          <p className="text-sm text-muted-foreground">
            {mode === "text"
              ? "Paste text for cross-model, burstiness, and humanizer analysis"
              : "Upload documents for the same deep analysis pipeline"}
          </p>
        </div>
      </div>

      <Badge
        variant={STATUS_VARIANT[status]}
        className={cn(
          "w-fit px-3 py-1 text-xs font-medium uppercase tracking-wide",
          status === "scanning" && "animate-pulse",
        )}
      >
        {STATUS_LABELS[status]}
      </Badge>
    </header>
  );
}
