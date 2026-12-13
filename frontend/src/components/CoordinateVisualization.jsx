import { useMemo } from "react";

export default function CoordinateVisualization({ query, data }) {
  const points = data?.allLocations || data?.results || [];
  const nearestIds = new Set((data?.results || []).map((p) => String(p.id)));

  const chart = useMemo(() => {
    const all = [...points, { id: "QUERY", x: Number(query.x), y: Number(query.y) }];
    const xs = all.map((p) => Number(p.x)).filter(Number.isFinite);
    const ys = all.map((p) => Number(p.y)).filter(Number.isFinite);
    // Fit the axes to the data, so real latitude/longitude values are visible.
    const padX = (Math.max(...xs) - Math.min(...xs)) * 0.05 || 1;
    const padY = (Math.max(...ys) - Math.min(...ys)) * 0.05 || 1;
    const minX = Math.min(...xs) - padX;
    const maxX = Math.max(...xs) + padX;
    const minY = Math.min(...ys) - padY;
    const maxY = Math.max(...ys) + padY;
    const px = (x) => 36 + ((x - minX) / (maxX - minX || 1)) * 328;
    const py = (y) => 244 - ((y - minY) / (maxY - minY || 1)) * 208;
    return { px, py };
  }, [points, query.x, query.y]);

  return (
    <section className="panel map-panel">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">COORDINATE VIEW</p>
          <h2>Location distribution</h2>
          <p className="muted">Longitude (X) against latitude (Y)</p>
        </div>
        <span className="heading-icon">⌖</span>
      </div>
      {points.length === 0 ? (
        <div className="empty-state compact"><p>Run a search to visualize the query and returned locations.</p></div>
      ) : (
        <div className="plot-wrap">
          <svg viewBox="0 0 390 280" role="img" aria-label="Plot of query point and returned locations">
            {[0, 1, 2, 3, 4].map((n) => <g key={n}><line x1={36 + n * 82} y1="24" x2={36 + n * 82} y2="244" className="grid-line" /><line x1="36" y1={24 + n * 55} x2="364" y2={24 + n * 55} className="grid-line" /></g>)}
            <line x1="36" y1="244" x2="370" y2="244" className="axis-line" />
            <line x1="36" y1="244" x2="36" y2="17" className="axis-line" />
            {points.map((p, i) => {
              const isNearest = nearestIds.has(String(p.id));
              return <g key={p.id ?? i}>
                <circle cx={chart.px(Number(p.x))} cy={chart.py(Number(p.y))} r={isNearest ? 6 : 3} className={isNearest ? "plot-point nearest" : "plot-point"} />
                {isNearest && <text x={chart.px(Number(p.x)) + 8} y={chart.py(Number(p.y)) - 8} className="plot-label">{p.id ?? p.name ?? `P${i + 1}`}</text>}
              </g>;
            })}
            <g>
              <circle cx={chart.px(Number(query.x))} cy={chart.py(Number(query.y))} r="7" className="query-point" />
              <text x={chart.px(Number(query.x)) + 10} y={chart.py(Number(query.y)) + 17} className="plot-label query-label">Query</text>
            </g>
            <text x="340" y="265" className="axis-label">Longitude</text>
            <text x="17" y="12" className="axis-label">Latitude</text>
          </svg>
          <div className="plot-legend">
            <span><i className="legend-dot query-dot" /> Query point</span>
            <span><i className="legend-dot nearest-dot" /> Returned nearest</span>
            <span><i className="legend-dot other-dot" /> Other location</span>
          </div>
        </div>
      )}
    </section>
  );
}
