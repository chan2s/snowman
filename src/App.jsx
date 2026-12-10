import LightTunnel from './components/LightTunnel.jsx';
import LyricsOverlay from './lyrics/LyricsOverlay.jsx';
import { lyrics } from './lyrics/lyrics.js';
import './App.css';

export default function App() {
  return (
    <main className="stage">
      {/* Existing ambient effect: props and behaviour unchanged. */}
      <LightTunnel
        cableColor="#8fd0ff"
        pulseColor="#ffffff"
        cableCount={56}
        pulseDensity={0.5}
        flowDirection="inward"
        speed={0.12}
        glow={1.2}
        mouseInteraction
        clickSurge
      />

      <LyricsOverlay lyrics={lyrics} />
    </main>
  );
}
