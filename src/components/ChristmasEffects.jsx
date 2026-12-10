import { useEffect, useRef } from 'react';
import './ChristmasEffects.css';

const COLORS = ['#ffd89a', '#d94d43', '#5cbd78', '#fff0cf'];

function LightStrand({ className, path, points }) {
  return (
    <svg className={`christmas-strand ${className}`} viewBox="0 0 1000 600" preserveAspectRatio="none" aria-hidden="true">
      <path className="strand-wire" d={path} />
      {points.map(([x, y], index) => (
        <circle
          key={`${x}-${y}`}
          className="strand-bulb"
          cx={x}
          cy={y}
          r={index % 4 === 0 ? 3.1 : 2.25}
          style={{ '--bulb-color': COLORS[index % COLORS.length], '--twinkle-delay': `${(index % 9) * -0.31}s` }}
        />
      ))}
    </svg>
  );
}

function Holly({ className }) {
  return (
    <svg className={`holly-sprig ${className}`} viewBox="0 0 100 80" aria-hidden="true">
      <path d="M47 54C35 42 26 29 15 14M49 53C61 40 71 27 85 15" fill="none" stroke="rgba(174,190,139,.65)" strokeWidth="2" />
      <path d="M35 39C19 42 10 34 9 22c9 1 17-2 21-9 9 7 12 16 5 26ZM62 39c14 2 25-5 28-17-10 0-17-4-20-11-10 6-14 15-8 27ZM48 52c-13 6-22 1-25-9 8-1 14-5 16-12 9 4 14 11 9 21ZM51 52c12 7 22 3 27-7-8-2-13-7-15-14-10 3-16 9-12 21Z" fill="#264d38" stroke="rgba(202,218,163,.23)" strokeWidth="1" />
      <circle cx="46" cy="43" r="4.2" fill="#b72c32" />
      <circle cx="55" cy="45" r="4.6" fill="#d94342" />
      <circle cx="51" cy="36" r="4" fill="#c53337" />
      <circle cx="49" cy="35" r="1.2" fill="#ffd9ad" opacity=".8" />
    </svg>
  );
}

export default function ChristmasEffects() {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    const context = canvas?.getContext('2d');
    if (!canvas || !context) return undefined;

    const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    let width = 0;
    let height = 0;
    let frame = 0;
    let flakes = [];
    let last = 0;

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
      width = rect.width;
      height = rect.height;
      canvas.width = Math.max(1, Math.round(width * dpr));
      canvas.height = Math.max(1, Math.round(height * dpr));
      context.setTransform(dpr, 0, 0, dpr, 0, 0);
      const count = Math.round(Math.min(105, Math.max(42, (width * height) / 17000)));
      flakes = Array.from({ length: count }, (_, index) => ({
        x: Math.random() * width,
        y: Math.random() * height,
        radius: 0.65 + Math.random() * (index % 9 === 0 ? 2.1 : 1.15),
        speed: 7 + Math.random() * 20,
        drift: (Math.random() - 0.5) * 10,
        phase: Math.random() * Math.PI * 2,
        flake: index % 13 === 0,
      }));
      draw(0);
    };

    const drawFlake = (flake, opacity) => {
      context.save();
      context.translate(flake.x, flake.y);
      context.rotate(flake.phase);
      context.strokeStyle = `rgba(255, 242, 220, ${opacity})`;
      context.lineWidth = 0.75;
      context.beginPath();
      for (let arm = 0; arm < 6; arm += 1) {
        context.rotate(Math.PI / 3);
        context.moveTo(0, 0);
        context.lineTo(0, flake.radius * 2.3);
        context.moveTo(0, flake.radius * 1.25);
        context.lineTo(-flake.radius * 0.45, flake.radius * 1.75);
        context.moveTo(0, flake.radius * 1.25);
        context.lineTo(flake.radius * 0.45, flake.radius * 1.75);
      }
      context.stroke();
      context.restore();
    };

    const draw = now => {
      context.clearRect(0, 0, width, height);
      const dt = last ? Math.min((now - last) / 1000, 0.05) : 0;
      last = now;
      flakes.forEach(flake => {
        if (!reducedMotion) {
          flake.y += flake.speed * dt;
          flake.x += (flake.drift + Math.sin(now / 1700 + flake.phase) * 5) * dt;
          if (flake.y > height + 10) { flake.y = -10; flake.x = Math.random() * width; }
          if (flake.x < -10) flake.x = width + 10;
          if (flake.x > width + 10) flake.x = -10;
          flake.phase += dt * 0.18;
        }
        const opacity = 0.2 + (Math.sin(now / 1100 + flake.phase) + 1) * 0.19;
        if (flake.flake) drawFlake(flake, opacity * 0.8);
        else {
          context.beginPath();
          context.fillStyle = `rgba(255, 245, 229, ${opacity})`;
          context.shadowColor = 'rgba(255, 226, 185, .75)';
          context.shadowBlur = flake.radius * 3.5;
          context.arc(flake.x, flake.y, flake.radius, 0, Math.PI * 2);
          context.fill();
          context.shadowBlur = 0;
        }
      });
      if (!reducedMotion) frame = requestAnimationFrame(draw);
    };

    const observer = new ResizeObserver(resize);
    observer.observe(canvas);
    resize();
    if (!reducedMotion) frame = requestAnimationFrame(draw);
    return () => {
      cancelAnimationFrame(frame);
      observer.disconnect();
    };
  }, []);

  return (
    <div className="christmas-effects" aria-hidden="true">
      <canvas ref={canvasRef} className="snow-canvas" />
      <LightStrand className="strand-top-left" path="M-30 36 C105 58 205 83 352 170" points={[[0,40],[38,47],[75,55],[111,62],[148,70],[184,79],[219,91],[254,108],[287,128],[319,150],[345,167]]} />
      <LightStrand className="strand-top-right" path="M1030 26 C900 52 790 91 650 174" points={[[1000,31],[965,37],[930,45],[894,54],[858,64],[823,75],[788,88],[753,104],[718,124],[683,147],[653,171]]} />
      <LightStrand className="strand-bottom-left" path="M-25 470 C115 458 226 425 360 345" points={[[0,469],[37,468],[74,462],[111,455],[149,446],[186,435],[222,422],[257,405],[293,385],[327,364],[357,347]]} />
      <LightStrand className="strand-bottom-right" path="M1025 462 C884 450 776 420 642 345" points={[[1000,460],[964,458],[927,453],[890,447],[853,438],[816,428],[780,415],[744,399],[709,381],[675,361],[644,345]]} />
      <Holly className="holly-left" />
      <Holly className="holly-right" />
    </div>
  );
}
