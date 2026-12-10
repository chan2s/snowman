# THE LAST SNOWFALL

A self-contained, 86-second animated short built with Python and Pygame. The
film draws its winter park, snowmen, camera shots, letterbox, snow, and title
card in code; no external art assets are required.

## Run

```powershell
python -m pip install -r requirements.txt
python the_last_snowfall.py
```

The window preserves the 16:9 film frame when resized. Playback begins
automatically at 60 FPS. **Space** or **P** pauses/resumes, **R** restarts, and
**Esc** quits.

## Light Tunnel (web)

A Vite + React app at the repository root renders the `LightTunnel` WebGL
component (`src/components/LightTunnel.jsx`) full-screen. Move the pointer to
steer the tunnel, click to send a surge of light down it.

```bash
npm install
npm run dev
```

`npm run build` writes a static bundle to `dist/`.

### Lyrics overlay

One lyric at a time is drawn in the exact center of the tunnel, in white with a
subtle glow, fading in and out on its own. There is no audio file, no player and
no controls: an elapsed-time timeline starts as soon as the page loads.

Edit the timeline in `src/lyrics/lyrics.js`:

```js
{ text: 'Dashing through the snow', startTime: 0.5, endTime: 4.0 }
```

Times are seconds of elapsed time; a line is visible while
`startTime <= elapsed < endTime`. Entries are shown in timeline order, and if
two overlap the one with the later `startTime` wins. The shipped lines are
public-domain *Jingle Bells* placeholder text with placeholder timings.
