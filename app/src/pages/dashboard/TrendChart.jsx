import { useLayoutEffect, useRef, useState } from "react";
import styles from "./Dashboard.module.css";
import { formatMoney } from "../../utils/format";

const HEIGHT = 240;
const TOP = 12;
const BASELINE = 212;
const GRID_STEP = (BASELINE - TOP) / 4;

/** Smallest scale that fits `max` and splits into four round gridline steps. */
function niceMax(max) {
  if (!max) return 4;
  const step = max / 4;
  const unit = 10 ** Math.floor(Math.log10(step));
  return Math.ceil(step / unit) * unit * 4;
}

/**
 * Paired bars: the previous period beside the current one.
 * Drawn at the card's real width, so bars and labels keep their size on any screen.
 */
export default function TrendChart({ labels, current, previous, currentLabel, previousLabel }) {
  const svgRef = useRef(null);
  const [width, setWidth] = useState(0);

  useLayoutEffect(() => {
    const svg = svgRef.current;
    const measure = () => setWidth(svg.getBoundingClientRect().width);
    measure();
    const observer = new ResizeObserver(measure);
    observer.observe(svg);
    return () => observer.disconnect();
  }, []);

  const max = niceMax(Math.max(...current, ...previous));
  const slot = width / labels.length;
  const barWidth = Math.min(28, slot * 0.32);

  const bar = (value, x, label, className) => {
    if (!value) return null;
    const height = (value / max) * (BASELINE - TOP);
    return (
      <rect x={x} y={BASELINE - height} width={barWidth} height={height} rx="3" className={className}>
        <title>{`${label}: ${formatMoney(value)}`}</title>
      </rect>
    );
  };

  return (
    <>
      <svg
        ref={svgRef}
        height={HEIGHT}
        className={styles.chart}
        role="img"
        aria-label={`Bar chart comparing ${currentLabel.toLowerCase()} with ${previousLabel.toLowerCase()}`}
      >
        {[0, 1, 2, 3].map((i) => (
          <line key={i} x1="0" y1={TOP + i * GRID_STEP} x2={width} y2={TOP + i * GRID_STEP} className={styles.gridline} />
        ))}
        <line x1="0" y1={BASELINE} x2={width} y2={BASELINE} className={styles.baseline} />
        {labels.map((label, i) => {
          const center = slot * (i + 0.5);
          return (
            <g key={label}>
              {bar(previous[i], center - 2 - barWidth, `${label}, ${previousLabel.toLowerCase()}`, styles.barPrevious)}
              {bar(current[i], center + 2, `${label}, ${currentLabel.toLowerCase()}`, styles.barCurrent)}
              <text x={center} y="232" className={styles.tick}>
                {label}
              </text>
            </g>
          );
        })}
      </svg>
      <div className={styles.legend}>
        <span className={styles.legendCurrent}>{currentLabel}</span>
        <span className={styles.legendPrevious}>{previousLabel}</span>
      </div>
    </>
  );
}
