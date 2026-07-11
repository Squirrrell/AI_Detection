"use client";

import type { SentenceResult } from "@/types/detection";
import { Badge } from "@/components/ui/badge";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";

interface SentenceTooltipProps {
  sentence: SentenceResult;
  children: React.ReactNode;
}

function formatPatternId(id: string): string {
  return id.replace(/_/g, " ");
}

export function SentenceTooltip({ sentence, children }: SentenceTooltipProps) {
  const hasFlags = sentence.flags.length > 0;

  if (!hasFlags) {
    return <>{children}</>;
  }

  const uniquePatterns = [...new Set(sentence.pattern_ids)];

  return (
    <Tooltip>
      <TooltipTrigger className="cursor-help underline decoration-dotted decoration-muted-foreground/50 underline-offset-2">
        {children}
      </TooltipTrigger>
      <TooltipContent side="top" className="max-w-72 text-xs leading-relaxed">
        <p className="mb-2 font-medium">
          {sentence.highlight === "humanized" ? "Suspected Humanized" : "AI Signal"}
          {" · "}
          {(sentence.ai_probability * 100).toFixed(0)}%
        </p>

        {uniquePatterns.length > 0 && (
          <div className="mb-2 flex flex-wrap gap-1">
            {uniquePatterns.map((patternId) => (
              <Badge key={patternId} variant="secondary" className="text-[10px]">
                {formatPatternId(patternId)}
              </Badge>
            ))}
          </div>
        )}

        <ul className="space-y-1 text-muted-foreground">
          {sentence.flags.map((flag) => (
            <li key={flag}>{flag}</li>
          ))}
        </ul>
      </TooltipContent>
    </Tooltip>
  );
}
