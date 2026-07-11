"use client";

import { useCallback, useRef, useState } from "react";
import { AlertTriangle, FileText, FileType, Upload } from "lucide-react";

import { AnalyzeToolbar } from "@/components/layout/AnalyzeToolbar";
import { HighlightedSentences } from "@/components/HighlightedSentences";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent } from "@/components/ui/card";
import { cn, formatFileSize } from "@/lib/utils";
import type { FileDetectionResult } from "@/types/detection";

interface FileModePanelProps {
  file: File | null;
  onFileSelect: (file: File | null) => void;
  isScanning: boolean;
  onAnalyze: () => void;
  canAnalyze: boolean;
  result: FileDetectionResult | null;
  error: string | null;
  onReset: () => void;
}

function FileIcon({ filename }: { filename: string }) {
  const ext = filename.split(".").pop()?.toLowerCase();
  if (ext === "pdf" || ext === "docx") {
    return <FileType className="size-10 text-muted-foreground" />;
  }
  return <FileText className="size-10 text-muted-foreground" />;
}

export function FileModePanel({
  file,
  onFileSelect,
  isScanning,
  onAnalyze,
  canAnalyze,
  result,
  error,
  onReset,
}: FileModePanelProps) {
  const inputRef = useRef<HTMLInputElement>(null);
  const [isDragging, setIsDragging] = useState(false);

  const handleFiles = useCallback(
    (files: FileList | null) => {
      if (!files?.length) return;
      onFileSelect(files[0]);
    },
    [onFileSelect],
  );

  const onDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(true);
  }, []);

  const onDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setIsDragging(false);
  }, []);

  const onDrop = useCallback(
    (e: React.DragEvent) => {
      e.preventDefault();
      setIsDragging(false);
      handleFiles(e.dataTransfer.files);
    },
    [handleFiles],
  );

  const meta = result ? (
    <>
      {result.filename} · {result.file_type.toUpperCase()} · {result.word_count}{" "}
      words · <span className="font-mono">{result.processing_ms}ms</span>
    </>
  ) : file ? (
    <>{file.name} selected · ready to analyze</>
  ) : (
    <>No file selected</>
  );

  return (
    <div className="flex h-full flex-col gap-4">
      <Card
        className={cn(
          "flex min-h-[420px] flex-1 flex-col border-border/60 bg-card/70 backdrop-blur-xl transition-colors",
          isDragging && "border-primary/50 ring-1 ring-primary/30",
        )}
        onDragOver={onDragOver}
        onDragLeave={onDragLeave}
        onDrop={onDrop}
      >
        <CardContent className="flex min-h-[420px] flex-1 flex-col p-0">
          {result ? (
            <HighlightedSentences sentences={result.sentences} />
          ) : (
            <div
              role="button"
              tabIndex={0}
              onClick={() => !isScanning && inputRef.current?.click()}
              onKeyDown={(e) => {
                if (e.key === "Enter" || e.key === " ") {
                  e.preventDefault();
                  if (!isScanning) inputRef.current?.click();
                }
              }}
              className={cn(
                "flex min-h-[420px] flex-1 cursor-pointer flex-col items-center justify-center gap-4 p-8",
                "text-center transition-colors hover:bg-muted/20",
                isScanning && "cursor-not-allowed opacity-70",
              )}
            >
              {file ? (
                <>
                  <FileIcon filename={file.name} />
                  <div>
                    <p className="text-base font-medium text-foreground">{file.name}</p>
                    <p className="mt-1 text-sm text-muted-foreground">
                      {formatFileSize(file.size)} · ready to analyze
                    </p>
                  </div>
                  <Badge variant="secondary">Drop another file to replace</Badge>
                </>
              ) : (
                <>
                  <div className="flex size-16 items-center justify-center rounded-2xl border border-border/60 bg-muted/30">
                    <Upload className="size-7 text-muted-foreground" />
                  </div>
                  <div>
                    <p className="text-base text-foreground">
                      Drop a document here, or click to browse
                    </p>
                    <p className="mt-2 text-sm text-muted-foreground">
                      Supports .txt, .md, .pdf, .docx · minimum 150 words
                    </p>
                  </div>
                </>
              )}
            </div>
          )}

          <input
            ref={inputRef}
            type="file"
            accept=".txt,.md,.pdf,.docx"
            className="hidden"
            onChange={(e) => {
              handleFiles(e.target.files);
              e.target.value = "";
            }}
          />
        </CardContent>
      </Card>

      <AnalyzeToolbar
        meta={meta}
        metaTone={file || result ? "success" : "default"}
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
