import LightTunnel from './components/LightTunnel.jsx';
import LyricsOverlay from './lyrics/LyricsOverlay.jsx';
import ChristmasEffects from './components/ChristmasEffects.jsx';
import { lyrics } from './lyrics/lyrics.js';
import './App.css';

export default function App() {
  return (
    <main className="stage">
      <LightTunnel
        cableColor="#f4b968"
        pulseColor="#fff1d2"
        tunnelColor="#a95d2a"
        tunnelOpacity={0.08}
        cableCount={64}
        pulseDensity={0.74}
        flowDirection="inward"
        speed={0.16}
        pulseSpeed={1.35}
        pulseLength={0.38}
        pulseBlend={0.7}
        thickness={0.28}
        waviness={0.38}
        sway={0}
        bend={0.2}
        glow={1.55}
        brightness={1.25}
        mouseInteraction={false}
        clickSurge={false}
      />

      <ChristmasEffects />
      <LyricsOverlay lyrics={lyrics} />
    </main>
  );
}
