import { Activity, Clock3, Calculator, Database } from "lucide-react";

function Metric({ icon: Icon, label, value, unit = "" }) {
  return (
    <div className="metric-card">
      <span className="metric-icon"><Icon size={17} /></span>
      <span className="metric-label">{label}</span>
      <strong>{value ?? "—"}{value !== undefined && value !== null ? unit : ""}</strong>
    </div>
  );
}

export default function PerformancePanel({ data }) {
  const hasMetrics = data && (
    data.executionTimeMs !== undefined ||
    data.distanceCalculations !== undefined ||
    data.indexBuildTimeMs !== undefined ||
    data.totalLocations !== undefined
  );

  return (
    <section className="panel performance-panel" id="performance">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">SEARCH METRICS</p>
          <h2>Performance overview</h2>
          <p className="muted">Metrics are populated only when supplied by the backend.</p>
        </div>
        <span className="heading-icon"><Activity size={19} /></span>
      </div>
      <div className="metrics-grid">
        <Metric icon={Clock3} label="Execution time" value={hasMetrics ? data.executionTimeMs : null} unit=" ms" />
        <Metric icon={Calculator} label="Distance calculations" value={hasMetrics ? data.distanceCalculations : null} />
        <Metric icon={Database} label="Index build time" value={hasMetrics ? data.indexBuildTimeMs : null} unit=" ms" />
        <Metric icon={Activity} label="Dataset locations" value={hasMetrics ? data.totalLocations : null} />
      </div>
      {!hasMetrics && <div className="metrics-placeholder">Run a search with the connected backend to display measured performance. No sample timings are shown.</div>}
      {data?.demo && <p className="demo-note">Performance values are intentionally unavailable in demo mode.</p>}
    </section>
  );
}