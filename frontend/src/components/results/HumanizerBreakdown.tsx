"use client";

import { useMemo, useState } from "react";

import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  HUMANIZER_CATEGORY_LABELS,
  type HumanizerCategory,
  type HumanizerPatternSummary,
} from "@/types/detection";

interface HumanizerBreakdownProps {
  summary: HumanizerPatternSummary[];
  flaggedSentenceCount: number;
}

const CATEGORY_ORDER: HumanizerCategory[] = [
  "content",
  "language",
  "style",
  "communication",
  "filler",
];

const MAX_VISIBLE = 8;

function categoryBar(count: number, maxCount: number): string {
  const filled = Math.max(1, Math.round((count / maxCount) * 4));
  return "█".repeat(filled) + "░".repeat(4 - filled);
}

export function HumanizerBreakdown({
  summary,
  flaggedSentenceCount,
}: HumanizerBreakdownProps) {
  const [expanded, setExpanded] = useState(false);

  const grouped = useMemo(() => {
    const map = new Map<HumanizerCategory, HumanizerPatternSummary[]>();
    for (const item of summary) {
      const list = map.get(item.category) ?? [];
      list.push(item);
      map.set(item.category, list);
    }
    return map;
  }, [summary]);

  if (summary.length === 0) {
    return null;
  }

  const maxCount = Math.max(...summary.map((s) => s.count));
  const visible = expanded ? summary : summary.slice(0, MAX_VISIBLE);
  const hiddenCount = summary.length - visible.length;

  return (
    <Card size="sm" className="border-amber-500/20 bg-amber-500/5">
      <CardHeader className="pb-2">
        <CardTitle className="text-sm font-medium text-amber-100">
          Writing pattern signals
        </CardTitle>
        <p className="text-xs text-amber-200/70">
          {flaggedSentenceCount} sentence
          {flaggedSentenceCount !== 1 ? "s" : ""} flagged · {summary.length} pattern
          {summary.length !== 1 ? "s" : ""} detected
        </p>
      </CardHeader>
      <CardContent className="space-y-4 pt-0">
        {CATEGORY_ORDER.map((category) => {
          const items = grouped.get(category);
          if (!items?.length) return null;

          const categoryTotal = items.reduce((sum, item) => sum + item.count, 0);

          return (
            <div key={category} className="space-y-1.5">
              <div className="flex items-center justify-between text-xs">
                <span className="font-medium text-amber-100/90">
                  {HUMANIZER_CATEGORY_LABELS[category]}
                </span>
                <span className="font-mono text-amber-200/60">
                  {categoryBar(categoryTotal, maxCount)} {categoryTotal}
                </span>
              </div>
              <ul className="space-y-1 pl-1">
                {items
                  .filter((item) => visible.some((v) => v.pattern_id === item.pattern_id))
                  .map((item) => (
                    <li
                      key={item.pattern_id}
                      className="flex items-center justify-between gap-2 text-xs text-amber-100/80"
                    >
                      <span>· {item.name}</span>
                      <Badge
                        variant="outline"
                        className="border-amber-500/30 text-[10px] text-amber-200"
                      >
                        {item.count}
                      </Badge>
                    </li>
                  ))}
              </ul>
            </div>
          );
        })}

        {hiddenCount > 0 && (
          <button
            type="button"
            onClick={() => setExpanded((value) => !value)}
            className="text-xs text-amber-300/80 underline-offset-2 hover:underline"
          >
            {expanded ? "Show fewer" : `+ ${hiddenCount} more pattern${hiddenCount !== 1 ? "s" : ""}`}
          </button>
        )}
      </CardContent>
    </Card>
  );
}
