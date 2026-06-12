import { useCallback, useEffect, useRef, useState } from "react";

const STALL_MS = 10_000;

export function StreamView() {
  const imgRef = useRef<HTMLImageElement>(null);
  const [backoff, setBackoff] = useState(500);
  const stallTimer = useRef<ReturnType<typeof setTimeout> | null>(null);
  const retryTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

  const connect = useCallback(() => {
    const el = imgRef.current;
    if (!el) return;
    const base = "/video_feed";
    el.src = `${base}?t=${Date.now()}`;
    setBackoff(500);
  }, []);

  useEffect(() => {
    connect();
    return () => {
      if (stallTimer.current) clearTimeout(stallTimer.current);
      if (retryTimer.current) clearTimeout(retryTimer.current);
    };
  }, [connect]);

  useEffect(() => {
    const onSaved = () => connect();
    window.addEventListener("rpi-camera-config-saved", onSaved);
    return () => window.removeEventListener("rpi-camera-config-saved", onSaved);
  }, [connect]);

  const onLoad = () => {
    if (stallTimer.current) clearTimeout(stallTimer.current);
    stallTimer.current = setTimeout(() => {
      connect();
    }, STALL_MS);
  };

  const onError = () => {
    if (retryTimer.current) clearTimeout(retryTimer.current);
    retryTimer.current = setTimeout(() => {
      setBackoff((b) => Math.min(b * 2, 10_000));
      connect();
    }, backoff);
  };

  return (
    <div className="rounded-xl overflow-hidden border border-slate-800 bg-black/40">
      <img
        ref={imgRef}
        data-testid="live-stream"
        alt="Live stream"
        className="w-full max-h-[80vh] object-contain mx-auto block"
        onLoad={onLoad}
        onError={onError}
      />
    </div>
  );
}
