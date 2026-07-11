"use client";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import type { DetectionResult } from "@/types/detection";

interface MetricsGridProps {
  result: DetectionResult;
}

function labelVariant(label: DetectionResult["perplexity"]["label"]) {
  if (label === "low") return "secondary" as const;
  if (label === "medium") return "outline" as const;
  return "destructive" as const;
}

function MetricCard({
  title,
  metric,
}: {
  title: string;
  metric: DetectionResult["perplexity"];
}) {
  return (
    <Card size="sm" className="border-border/60 bg-background/40">
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between gap-2">
          <CardTitle className="text-xs uppercase tracking-widest text-muted-foreground">
            {title}
          </CardTitle>
          <Badge variant={labelVariant(metric.label)} className="text-[10px] uppercase">
            {metric.label}
          </Badge>
        </div>
      </CardHeader>
      <CardContent className="pt-0">
        <div className="font-heading text-2xl font-semibold text-foreground">
          {metric.score}
        </div>
        <p className="mt-2 text-xs leading-relaxed text-muted-foreground">
          {metric.interpretation}
        </p>
      </CardContent>
    </Card>
  );
}

export function MetricsGrid({ result }: MetricsGridProps) {
  return (
    <div className="grid gap-3">
      <MetricCard title="Cross-model" metric={result.perplexity} />
      <MetricCard title="Burstiness" metric={result.burstiness} />
    </div>
  );
}
