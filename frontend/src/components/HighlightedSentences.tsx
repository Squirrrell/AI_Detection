"use client";

import type { SentenceResult } from "@/types/detection";
import { cn } from "@/lib/utils";
import { SentenceTooltip } from "./SentenceTooltip";

interface HighlightedSentencesProps {
  sentences: SentenceResult[];
}

export function HighlightedSentences({ sentences }: HighlightedSentencesProps) {
  return (
    <div className="flex-1 overflow-y-auto p-5 text-base leading-relaxed text-foreground/90">
      {sentences.map((sentence) => (
        <SentenceTooltip key={sentence.index} sentence={sentence}>
          <span
            className={cn(
              sentence.highlight === "ai" && "highlight-ai",
              sentence.highlight === "humanized" && "highlight-humanized",
            )}
          >
            {sentence.text}{" "}
          </span>
        </SentenceTooltip>
      ))}
    </div>
  );
}
