"use client";

import { Loader2, Scan } from "lucide-react";

import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";

interface AnalyzeToolbarProps {
  meta: React.ReactNode;
  metaTone?: "default" | "warning" | "success";
  canAnalyze: boolean;
  isScanning: boolean;
  hasResult: boolean;
  onAnalyze: () => void;
  onReset: () => void;
}

export function AnalyzeToolbar({
  meta,
  metaTone = "default",
  canAnalyze,
  isScanning,
  hasResult,
  onAnalyze,
  onReset,
}: AnalyzeToolbarProps) {
  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
      <div
        className={cn(
          "text-sm text-muted-foreground",
          metaTone === "warning" && "text-amber-400/90",
          metaTone === "success" && "text-emerald-400/90",
        )}
      >
        {meta}
      </div>

      <div className="flex items-center gap-2">
        {hasResult && (
          <Button type="button" variant="ghost" size="sm" onClick={onReset}>
            Analyze another
          </Button>
        )}

        <Button
          type="button"
          size="lg"
          disabled={!canAnalyze || isScanning}
          onClick={() => {
            void onAnalyze();
          }}
          className="min-w-[132px] rounded-full"
        >
          {isScanning ? (
            <>
              <Loader2 className="size-4 animate-spin" />
              Scanning
            </>
          ) : (
            <>
              <Scan className="size-4" />
              Analyze
            </>
          )}
        </Button>
      </div>
    </div>
  );
}
