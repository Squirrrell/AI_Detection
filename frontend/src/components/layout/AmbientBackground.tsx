"use client";

import dynamic from "next/dynamic";
import { useEffect, useState } from "react";

const Lightfall = dynamic(() => import("@/components/Lightfall"), {
  ssr: false,
});

export function AmbientBackground() {
  const [ready, setReady] = useState(false);

  useEffect(() => {
    setReady(true);
  }, []);

  return (
    <div
      className="pointer-events-none fixed inset-0 z-0 h-svh w-svw"
      style={{ backgroundColor: "#0A0E07" }}
      aria-hidden
    >
      {ready ? (
        <div className="absolute inset-0 size-full">
          <Lightfall
            colors={["#e18d53", "#9aff00", "#84CC16"]}
            backgroundColor="#0A0E07"
            speed={0.5}
            streakCount={3}
            streakWidth={1}
            streakLength={1}
            density={0.6}
            twinkle={0.8}
            glow={0.7}
            backgroundGlow={0}
            zoom={2.4}
            opacity={0.4}
            mouseInteraction
            mouseStrength={0.4}
            mouseRadius={1}
          />
        </div>
      ) : null}
    </div>
  );
}
