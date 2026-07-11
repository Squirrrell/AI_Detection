"use client";

import { FileUp, Type } from "lucide-react";

import { Tabs, TabsList, TabsTrigger } from "@/components/ui/tabs";
import type { AnalysisMode } from "@/types/detection";

interface ModeToggleProps {
  mode: AnalysisMode;
  onModeChange: (mode: AnalysisMode) => void;
}

export function ModeToggle({ mode, onModeChange }: ModeToggleProps) {
  return (
    <Tabs
      value={mode}
      onValueChange={(value) => onModeChange(value as AnalysisMode)}
    >
      <TabsList className="h-10 w-full max-w-xs bg-muted/60 p-1">
        <TabsTrigger value="text" className="flex-1 gap-2 px-4">
          <Type className="size-4" />
          Text
        </TabsTrigger>
        <TabsTrigger value="files" className="flex-1 gap-2 px-4">
          <FileUp className="size-4" />
          Files
        </TabsTrigger>
      </TabsList>
    </Tabs>
  );
}
