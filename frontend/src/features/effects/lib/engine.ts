// Vẽ hiệu ứng trên một <canvas> (F13). Không phụ thuộc React.
// Giữ nhẹ cho điện thoại: số hạt giới hạn theo diện tích, tối đa ~30 khung/giây, dừng khi ẩn tab.
import type { Season } from "./season";

export type Palette = { brand: string; accent: string; gold: string; red: string };

type Bubble = { x: number; y: number; r: number; vy: number; phase: number; color: string; alpha: number };
type Flake = { x: number; y: number; r: number; vy: number; phase: number; spin: number; angle: number };
type Spark = { x: number; y: number; vx: number; vy: number; life: number; ttl: number; color: string };
type Rocket = { x: number; y: number; vy: number; targetY: number; color: string };

const FRAME_MS = 1000 / 30;

export function startEffect(canvas: HTMLCanvasElement, season: Season, palette: Palette): () => void {
  const ctx = canvas.getContext("2d");
  if (!ctx) return () => undefined;

  let width = 0;
  let height = 0;
  const resize = () => {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  };
  resize();
  window.addEventListener("resize", resize);

  const area = () => (width * height) / (390 * 844); // 1 = màn điện thoại thường
  const rand = (a: number, b: number) => a + Math.random() * (b - a);

  // ---- Bong bóng (ngày thường): ít, chậm, mờ.
  const bubbles: Bubble[] = [];
  const newBubble = (anywhere: boolean): Bubble => ({
    x: rand(0, width),
    y: anywhere ? rand(0, height) : height + 30,
    r: rand(8, 22),
    vy: rand(10, 22),
    phase: rand(0, Math.PI * 2),
    color: Math.random() < 0.75 ? palette.brand : palette.accent,
    alpha: rand(0.07, 0.13),
  });

  // ---- Bông tuyết (Noel)
  const flakes: Flake[] = [];
  const newFlake = (anywhere: boolean): Flake => ({
    x: rand(0, width),
    y: anywhere ? rand(-height, height) : -10,
    r: rand(2, 6),
    vy: rand(18, 45),
    phase: rand(0, Math.PI * 2),
    spin: rand(-0.6, 0.6),
    angle: rand(0, Math.PI),
  });

  // ---- Pháo hoa (Tết)
  const rockets: Rocket[] = [];
  const sparks: Spark[] = [];
  let nextLaunch = 400;
  const fireColors = season === "tet-nguyen-dan" ? [palette.red, palette.gold, palette.accent, palette.red] : [palette.brand, palette.accent, palette.gold];

  if (season === "binh-thuong") {
    const n = Math.min(14, Math.round(8 * area()));
    for (let i = 0; i < n; i++) bubbles.push(newBubble(true));
  } else if (season === "noel") {
    const n = Math.min(90, Math.round(45 * area()));
    for (let i = 0; i < n; i++) flakes.push(newFlake(true));
  }

  const drawFlake = (f: Flake) => {
    ctx.save();
    ctx.translate(f.x, f.y);
    ctx.rotate(f.angle);
    if (f.r < 3.5) {
      ctx.fillStyle = palette.brand;
      ctx.beginPath();
      ctx.arc(0, 0, f.r, 0, Math.PI * 2);
      ctx.fill();
    } else {
      // Bông 6 cánh: màu chính, độ mờ thấp, để vẫn thấy trên nền sáng mà không lấn chữ.
      ctx.strokeStyle = palette.brand;
      ctx.lineWidth = 1.6;
      ctx.lineCap = "round";
      for (let i = 0; i < 6; i++) {
        ctx.rotate(Math.PI / 3);
        ctx.beginPath();
        ctx.moveTo(0, 0);
        ctx.lineTo(0, f.r * 1.6);
        ctx.moveTo(0, f.r * 0.9);
        ctx.lineTo(f.r * 0.45, f.r * 1.25);
        ctx.stroke();
      }
    }
    ctx.restore();
  };

  const step = (dt: number, t: number) => {
    ctx.clearRect(0, 0, width, height);
    const s = dt / 1000;

    for (let i = 0; i < bubbles.length; i++) {
      const b = bubbles[i];
      b.y -= b.vy * s;
      const x = b.x + Math.sin(t / 1600 + b.phase) * 12;
      if (b.y < -b.r * 2) bubbles[i] = newBubble(false);
      ctx.globalAlpha = b.alpha;
      ctx.fillStyle = b.color;
      ctx.beginPath();
      ctx.arc(x, b.y, b.r, 0, Math.PI * 2);
      ctx.fill();
      ctx.globalAlpha = Math.min(1, b.alpha * 2);
      ctx.strokeStyle = b.color;
      ctx.lineWidth = 1.2;
      ctx.stroke();
    }

    for (let i = 0; i < flakes.length; i++) {
      const f = flakes[i];
      f.y += f.vy * s;
      f.x += Math.sin(t / 1400 + f.phase) * 0.4;
      f.angle += f.spin * s;
      if (f.y > height + 10) flakes[i] = newFlake(false);
      ctx.globalAlpha = 0.35;
      drawFlake(f);
    }

    if (season === "tet-duong-lich" || season === "tet-nguyen-dan") {
      nextLaunch -= dt;
      if (nextLaunch <= 0 && rockets.length < 3) {
        rockets.push({
          x: rand(width * 0.15, width * 0.85),
          y: height + 5,
          vy: rand(height * 0.7, height * 0.95),
          targetY: rand(height * 0.12, height * 0.4),
          color: fireColors[Math.floor(Math.random() * fireColors.length)],
        });
        nextLaunch = rand(900, 1700);
      }
      for (let i = rockets.length - 1; i >= 0; i--) {
        const r = rockets[i];
        r.y -= r.vy * s;
        ctx.globalAlpha = 0.8;
        ctx.fillStyle = r.color;
        ctx.fillRect(r.x - 1, r.y, 2, 10);
        if (r.y <= r.targetY) {
          rockets.splice(i, 1);
          const count = 36;
          for (let k = 0; k < count; k++) {
            const a = (k / count) * Math.PI * 2;
            const v = rand(70, 140);
            sparks.push({ x: r.x, y: r.y, vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: 0, ttl: rand(900, 1400), color: k % 3 === 0 ? palette.gold : r.color });
          }
        }
      }
      for (let i = sparks.length - 1; i >= 0; i--) {
        const p = sparks[i];
        p.life += dt;
        if (p.life >= p.ttl) {
          sparks.splice(i, 1);
          continue;
        }
        p.vy += 60 * s; // trọng lực nhẹ
        p.vx *= 0.985;
        p.vy *= 0.985;
        p.x += p.vx * s;
        p.y += p.vy * s;
        ctx.globalAlpha = 0.85 * (1 - p.life / p.ttl);
        ctx.fillStyle = p.color;
        ctx.beginPath();
        ctx.arc(p.x, p.y, 2.2, 0, Math.PI * 2);
        ctx.fill();
      }
    }
    ctx.globalAlpha = 1;
  };

  let raf = 0;
  let last = performance.now();
  let acc = 0;
  const loop = (now: number) => {
    raf = requestAnimationFrame(loop);
    const dt = Math.min(now - last, 100); // quay lại sau khi ẩn tab: không nhảy cóc
    last = now;
    acc += dt;
    if (acc < FRAME_MS) return;
    step(acc, now);
    acc = 0;
  };
  const onVisibility = () => {
    cancelAnimationFrame(raf);
    if (document.visibilityState === "visible") {
      last = performance.now();
      raf = requestAnimationFrame(loop);
    }
  };
  document.addEventListener("visibilitychange", onVisibility);
  raf = requestAnimationFrame(loop);

  return () => {
    cancelAnimationFrame(raf);
    window.removeEventListener("resize", resize);
    document.removeEventListener("visibilitychange", onVisibility);
    ctx.clearRect(0, 0, width, height);
  };
}
