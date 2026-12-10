import { useEffect, useState } from 'react';
import './LyricsOverlay.css';

const FADE_SECONDS = 0.6;

/** Seconds of elapsed time since the page loaded, refreshed on each frame. */
function useElapsedTime() {
  const [elapsed, setElapsed] = useState(0);

  useEffect(() => {
    const startedAt = performance.now();
    let frame = 0;
    let last = -1;

    const tick = now => {
      const seconds = (now - startedAt) / 1000;
      // ~30 updates per second is smooth for fades and cheap to render.
      if (seconds - last >= 1 / 30) {
        last = seconds;
        setElapsed(seconds);
      }
      frame = requestAnimationFrame(tick);
    };

    frame = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(frame);
  }, []);

  return elapsed;
}

/** The lyric whose [startTime, endTime) contains the given time. */
const pickActiveLyric = (lyrics, time) => {
  let winner = null;
  for (const entry of lyrics) {
    if (entry.startTime <= time && time < entry.endTime) {
      if (!winner || entry.startTime >= winner.startTime) winner = entry;
    }
  }
  return winner;
};

/**
 * Draws the single active lyric in the exact center of the stage.
 * Opacity comes from the elapsed clock, so fades are smooth and always in
 * step with the timeline.
 */
export default function LyricsOverlay({ lyrics }) {
  const elapsed = useElapsedTime();
  const active = pickActiveLyric(lyrics, elapsed);

  if (!active || !active.text.trim()) return null;

  const span = Math.max(0, active.endTime - active.startTime);
  const fade = Math.max(0.001, Math.min(FADE_SECONDS, span / 2));
  const opacity = Math.max(
    0,
    Math.min(1, (elapsed - active.startTime) / fade, (active.endTime - elapsed) / fade),
  );

  return (
    <div className="lyrics-overlay" aria-live="polite" aria-atomic="true">
      <p key={active.text} className="lyrics-line" style={{ opacity }}>
        {active.text}
      </p>
    </div>
  );
}
