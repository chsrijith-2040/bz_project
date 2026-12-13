import { Search, RotateCcw } from "lucide-react";

export default function SearchForm({ values, onChange, onSubmit, onReset, loading }) {
  return (
    <form className="panel search-panel" onSubmit={onSubmit}>
      <div className="panel-heading">
        <div>
          <p className="eyebrow">SEARCH CONFIGURATION</p>
          <h2>Set your search point</h2>
          <p className="muted">Choose a location and how many nearby places to find.</p>
        </div>
        <span className="step-number">01</span>
      </div>

      <div className="form-grid">
        <label className="field">
          <span>Longitude (X)</span>
          <input type="number" step="any" value={values.x} onChange={(e) => onChange("x", e.target.value)} placeholder="e.g. 78.45" />
        </label>
        <label className="field">
          <span>Latitude (Y)</span>
          <input type="number" step="any" value={values.y} onChange={(e) => onChange("y", e.target.value)} placeholder="e.g. 17.40" />
        </label>
        <label className="field">
          <span>Nearest places (K)</span>
          <input type="number" min="1" step="1" value={values.k} onChange={(e) => onChange("k", e.target.value)} placeholder="e.g. 5" />
        </label>
      </div>

      <div className="field method-field">
        <span>Search algorithm</span>
        <div className="method-options">
          <label className={`method-option ${values.method === "grid" ? "selected" : ""}`}>
            <input type="radio" name="method" value="grid" checked={values.method === "grid"} onChange={() => onChange("method", "grid")} />
            <span className="method-icon grid-icon">▦</span>
            <span><strong>H3 grid search</strong><small>Hexagonal spatial index</small></span>
          </label>
          <label className={`method-option ${values.method === "bruteForce" ? "selected" : ""}`}>
            <input type="radio" name="method" value="bruteForce" checked={values.method === "bruteForce"} onChange={() => onChange("method", "bruteForce")} />
            <span className="method-icon brute-icon">⌕</span>
            <span><strong>Brute-force search</strong><small>Linear scan baseline</small></span>
          </label>
        </div>
      </div>

      <div className="form-actions">
        <button className="button button-primary" type="submit" disabled={loading}>
          <Search size={17} /> {loading ? "Searching..." : "Find nearest places"}
        </button>
        <button className="button button-quiet" type="button" onClick={onReset} disabled={loading}>
          <RotateCcw size={16} /> Reset
        </button>
      </div>
      <p className="form-note">Simulated places around Hyderabad (latitude 17.30-17.55, longitude 78.30-78.60). Distances are in km.</p>
    </form>
  );
}
