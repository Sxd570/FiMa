import { useEffect, useRef } from "react";
import ui from "./ui.module.css";

/**
 * Calls `onReach` once when the end of a scrolling list comes near. Put it last
 * in the list's positioned wrapper and only render it while there is more to load:
 * mounting it again after a page has loaded is what arms it for the next one.
 */
export default function LoadMoreTrigger({ onReach }) {
  const ref = useRef(null);
  const onReachRef = useRef(onReach);

  useEffect(() => {
    onReachRef.current = onReach;
  });

  useEffect(() => {
    const observer = new IntersectionObserver((entries) => {
      if (!entries.some((entry) => entry.isIntersecting)) return;
      observer.disconnect();
      onReachRef.current();
    });
    observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);

  return <div ref={ref} aria-hidden="true" className={ui.loadMoreTrigger} />;
}
