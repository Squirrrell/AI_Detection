"use client";

import CountUp from "@/components/CountUp";
import { Badge } from "@/components/ui/badge";
import { scoreColor } from "@/lib/utils";
import type { ConfidenceDetail } from "@/types/detection";

interface ScoreDisplayProps {
  score: number;
  confidence: ConfidenceDetail;
}

const CONFIDENCE_VARIANT: Record<
  ConfidenceDetail["level"],
  "default" | "secondary" | "outline"
> = {
  high: "default",
  medium: "secondary",
  low: "outline",
};

export function ScoreDisplay({ score, confidence }: ScoreDisplayProps) {
  const color = scoreColor(score);
  const radius = 52;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;

  return (
    <div className="flex flex-col items-center gap-3">
      <div className="relative flex size-36 items-center justify-center">
        <svg className="size-full -rotate-90" viewBox="0 0 120 120">
          <circle
            cx="60"
            cy="60"
            r={radius}
            fill="none"
            stroke="currentColor"
            strokeWidth="8"
            className="text-muted/40"
          />
          <circle
            cx="60"
            cy="60"
            r={radius}
            fill="none"
            stroke={color}
            strokeWidth="8"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            className="transition-all duration-1000 ease-out"
          />
        </svg>
        <div className="absolute text-center">
          <div className="font-heading text-4xl font-semibold" style={{ color }}>
            <CountUp to={Math.round(score)} duration={1.2} />
            <span className="text-2xl">%</span>
          </div>
          <div className="mt-1 text-[10px] uppercase tracking-widest text-muted-foreground">
            Estimated AI likelihood
          </div>
        </div>
      </div>

      <Badge variant={CONFIDENCE_VARIANT[confidence.level]} className="text-xs">
        {confidence.label}
      </Badge>

      <p className="max-w-[240px] text-center text-[11px] leading-relaxed text-muted-foreground">
        {confidence.disclaimer}
      </p>
    </div>
  );
}
