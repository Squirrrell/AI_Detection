import { Suspense } from "react";

import { AnalysisShell } from "@/components/layout/AnalysisShell";
import { Skeleton } from "@/components/ui/skeleton";

function PageFallback() {
  return (
    <div className="mx-auto flex min-h-screen max-w-7xl flex-col gap-6 px-4 py-8 md:px-8">
      <Skeleton className="h-16 w-full max-w-md rounded-xl" />
      <Skeleton className="h-10 w-full max-w-xs rounded-lg" />
      <div className="flex flex-1 flex-col gap-6 lg:flex-row">
        <Skeleton className="min-h-[480px] flex-1 rounded-xl" />
        <Skeleton className="h-[520px] w-full rounded-xl lg:w-[380px]" />
      </div>
    </div>
  );
}

export default function Home() {
  return (
    <Suspense fallback={<PageFallback />}>
      <AnalysisShell />
    </Suspense>
  );
}
