import { useEffect, useRef, useState } from "react";

type Props = { src: string; duration: number; markerAt: number; markerLabel?: string };

export function AudioTimeline({ src, duration, markerAt, markerLabel = "Marqueur" }: Props) {
  const audioRef = useRef<HTMLAudioElement>(null);
  const [time, setTime] = useState(0);

  useEffect(() => {
    let raf = 0;
    const tick = () => {
      const a = audioRef.current;
      if (a) setTime(a.currentTime);
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(raf);
  }, []);

  const pct = (t: number) => `${Math.min(100, Math.max(0, (t / Math.max(duration, 0.01)) * 100))}%`;
  const passed = time >= markerAt;

  return (
    <div className="space-y-3">
      <audio ref={audioRef} src={src} controls className="w-full" />
      <div
        className="relative h-10 cursor-pointer overflow-hidden rounded-md border border-border bg-muted"
        role="presentation"
        onClick={(e) => {
          const a = audioRef.current;
          if (!a) return;
          const r = e.currentTarget.getBoundingClientRect();
          a.currentTime = ((e.clientX - r.left) / r.width) * duration;
        }}
      >
        <div className="absolute inset-y-0 left-0 bg-primary/20" style={{ width: pct(time) }} />
        <div className="absolute inset-y-0 w-0.5 bg-accent" style={{ left: pct(markerAt) }} />
        <span
          className="absolute top-1 -translate-x-1/2 rounded bg-accent px-1.5 text-[10px] font-semibold text-accent-foreground"
          style={{ left: pct(markerAt) }}
        >
          {markerLabel}
        </span>
        <div className="absolute inset-y-0 w-0.5 bg-primary" style={{ left: pct(time) }} />
      </div>
      <div className="flex justify-between font-mono text-xs text-muted-foreground">
        <span>{time.toFixed(1)} s</span>
        <span className={passed ? "text-accent" : ""}>
          {passed ? "Après le marqueur" : `Marqueur à ${markerAt.toFixed(1)} s`}
        </span>
        <span>{duration.toFixed(1)} s</span>
      </div>
    </div>
  );
}
