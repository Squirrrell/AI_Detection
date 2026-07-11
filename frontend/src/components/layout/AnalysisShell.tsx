"use client";

import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";

import { AppHeader } from "@/components/AppHeader";
import { FileModePanel } from "@/components/input/FileModePanel";
import { TextModePanel } from "@/components/input/TextModePanel";
import { ModeToggle } from "@/components/layout/ModeToggle";
import { ResultsPanel } from "@/components/results/ResultsPanel";
import { useAnalyzer } from "@/hooks/useAnalyzer";
import { useFileAnalyzer } from "@/hooks/useFileAnalyzer";
import { countWords } from "@/lib/utils";
import type { AnalysisMode } from "@/types/detection";

export function AnalysisShell() {
  const searchParams = useSearchParams();
  const [mode, setMode] = useState<AnalysisMode>("text");

  useEffect(() => {
    if (searchParams.get("mode") === "files") {
      setMode("files");
    }
  }, [searchParams]);

  const textAnalyzer = useAnalyzer();
  const fileAnalyzer = useFileAnalyzer();

  const activeAnalyzer = mode === "text" ? textAnalyzer : fileAnalyzer;
  const textWordCount = countWords(textAnalyzer.text);
  const textCanAnalyze =
    textWordCount >= textAnalyzer.minWords &&
    textAnalyzer.status !== "scanning" &&
    !textAnalyzer.result;

  return (
    <div className="mx-auto flex min-h-screen max-w-7xl flex-col px-4 py-6 md:px-8 lg:py-8">
        <AppHeader status={activeAnalyzer.status} mode={mode} />

        <div className="mt-6">
          <ModeToggle mode={mode} onModeChange={setMode} />
        </div>

        <div className="mt-6 flex flex-1 flex-col gap-6 lg:flex-row lg:items-start lg:gap-8">
          <section className="flex min-h-[480px] flex-1 flex-col">
            {mode === "text" ? (
              <TextModePanel
                text={textAnalyzer.text}
                onChange={textAnalyzer.setText}
                minWords={textAnalyzer.minWords}
                isLocked={textAnalyzer.isLocked}
                isScanning={textAnalyzer.status === "scanning"}
                onAnalyze={textAnalyzer.analyze}
                canAnalyze={textCanAnalyze}
                result={textAnalyzer.result}
                error={textAnalyzer.error}
                onReset={textAnalyzer.reset}
              />
            ) : (
              <FileModePanel
                file={fileAnalyzer.file}
                onFileSelect={fileAnalyzer.selectFile}
                isScanning={fileAnalyzer.status === "scanning"}
                onAnalyze={fileAnalyzer.analyze}
                canAnalyze={fileAnalyzer.canAnalyze}
                result={fileAnalyzer.result}
                error={fileAnalyzer.error}
                onReset={fileAnalyzer.reset}
              />
            )}
          </section>

          <aside className="w-full lg:w-[380px] lg:shrink-0">
            <ResultsPanel
              mode={mode}
              status={activeAnalyzer.status}
              result={activeAnalyzer.result}
            />
          </aside>
        </div>
    </div>
  );
}
