import { motion, useMotionValue, useSpring, useTransform } from "framer-motion";
import { useEffect, useRef, useState } from "react";

const interactive = "a, button, [role='button'], input, select, textarea, summary, .tab, .nav-link, .assistant-launcher";

const positionSpring = { stiffness: 700, damping: 24, mass: 0.22, restDelta: 0.05, restSpeed: 0.5 };
const opacitySpring = { stiffness: 520, damping: 34, mass: 0.25, restDelta: 0.005, restSpeed: 0.01 };
const scaleSpring = { stiffness: 520, damping: 30, mass: 0.25, restDelta: 0.002, restSpeed: 0.01 };

export function CustomCursor() {
  const x = useMotionValue(-100);
  const y = useMotionValue(-100);
  const ringX = useSpring(x, positionSpring);
  const ringY = useSpring(y, positionSpring);
  const visibility = useMotionValue(0);
  const activeValue = useMotionValue(0);
  const ringOpacity = useSpring(visibility, opacitySpring);
  const dotOpacity = useSpring(visibility, opacitySpring);
  const ringScaleTarget = useTransform(activeValue, [0, 1], [1, 1.7]);
  const dotScaleTarget = useTransform(activeValue, [0, 1], [1, 0.65]);
  const ringScale = useSpring(ringScaleTarget, scaleSpring);
  const dotScale = useSpring(dotScaleTarget, scaleSpring);
  const [enabled, setEnabled] = useState(false);
  const ringRef = useRef<HTMLDivElement>(null);
  const dotRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const coarse = window.matchMedia("(pointer: coarse)");
    const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
    const update = () => setEnabled(!coarse.matches && !reduced.matches);
    update();
    coarse.addEventListener("change", update);
    reduced.addEventListener("change", update);
    return () => {
      coarse.removeEventListener("change", update);
      reduced.removeEventListener("change", update);
    };
  }, []);

  useEffect(() => {
    if (!enabled) return;

    const root = document.documentElement;
    root.classList.add("custom-cursor");
    let seeded = false;
    let pointerX = -100;
    let pointerY = -100;
    let visibleNow = false;
    let activeNow = false;
    let recheckFrame = 0;

    const matchesInteractive = (target: EventTarget | null) =>
      target instanceof Element && Boolean(target.closest(interactive));

    const setVisibleNow = (value: boolean) => {
      if (value === visibleNow) return;
      visibleNow = value;
      visibility.set(value ? 1 : 0);
    };

    const setActiveNow = (value: boolean) => {
      if (value === activeNow) return;
      activeNow = value;
      activeValue.set(value ? 1 : 0);
      ringRef.current?.setAttribute("data-active", value ? "true" : "false");
      dotRef.current?.setAttribute("data-active", value ? "true" : "false");
    };

    const move = (event: PointerEvent) => {
      pointerX = event.clientX;
      pointerY = event.clientY;
      if (!seeded) {
        seeded = true;
        x.jump(pointerX);
        y.jump(pointerY);
        ringX.jump(pointerX);
        ringY.jump(pointerY);
      }
      x.set(pointerX);
      y.set(pointerY);
      setVisibleNow(true);
      setActiveNow(matchesInteractive(event.target));
    };

    const over = (event: PointerEvent) => {
      setActiveNow(matchesInteractive(event.target));
    };

    const leave = () => {
      setVisibleNow(false);
      setActiveNow(false);
    };

    const recheck = () => {
      if (!seeded || document.hidden) return;
      setActiveNow(matchesInteractive(document.elementFromPoint(pointerX, pointerY)));
    };

    const scheduleRecheck = () => {
      if (recheckFrame) cancelAnimationFrame(recheckFrame);
      recheckFrame = requestAnimationFrame(() => {
        recheckFrame = 0;
        recheck();
      });
    };

    const visibilityChange = () => {
      if (document.hidden) leave();
      else scheduleRecheck();
    };

    window.addEventListener("pointermove", move, { passive: true });
    window.addEventListener("pointerover", over, { passive: true });
    window.addEventListener("pointerdown", scheduleRecheck, { passive: true });
    window.addEventListener("keydown", scheduleRecheck);
    window.addEventListener("blur", leave);
    document.addEventListener("pointerleave", leave);
    document.addEventListener("visibilitychange", visibilityChange);

    return () => {
      root.classList.remove("custom-cursor");
      if (recheckFrame) cancelAnimationFrame(recheckFrame);
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerover", over);
      window.removeEventListener("pointerdown", scheduleRecheck);
      window.removeEventListener("keydown", scheduleRecheck);
      window.removeEventListener("blur", leave);
      document.removeEventListener("pointerleave", leave);
      document.removeEventListener("visibilitychange", visibilityChange);
    };
  }, [enabled, x, y, ringX, ringY, visibility, activeValue]);

  if (!enabled) return null;

  return (
    <div className="cursor-layer" aria-hidden="true">
      <motion.div
        ref={ringRef}
        className="cursor-ring"
        data-active="false"
        style={{ x: ringX, y: ringY, opacity: ringOpacity, scale: ringScale }}
        initial={false}
      />
      <motion.div
        ref={dotRef}
        className="cursor-dot"
        data-active="false"
        style={{ x, y, opacity: dotOpacity, scale: dotScale }}
        initial={false}
      />
    </div>
  );
}
