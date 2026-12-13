import { Target } from "lucide-react";
import ResultCard from "./ResultCard.jsx";

export default function ResultsList({ data }) {
  const results = data?.results || [];
  return (
    <section className="panel results-panel" aria-live="polite">
      <div className="panel-heading">
        <div>
          <p className="eyebrow">SEARCH OUTPUT</p>
          <h2>Nearest locations</h2>
          <p className="muted">{results.length} result{results.length === 1 ? "" : "s"} returned</p>
        </div>
        <span className="heading-icon"><Target size={19} /></span>
      </div>
      {!data ? (
        <div className="empty-state">
          <span className="empty-icon"><Target size={25} /></span>
          <strong>Your results will appear here</strong>
          <p>Enter a query point and run a search to see the nearest locations.</p>
        </div>
      ) : results.length === 0 ? (
        <div className="empty-state"><strong>No locations returned</strong><p>Try another query point or check the dataset.</p></div>
      ) : (
        <div className="results-list">
          {results.map((item, index) => <ResultCard key={item.id ?? `${item.x}-${item.y}-${index}`} item={item} rank={index + 1} />)}
        </div>
      )}
      {data?.demo && <p className="demo-note">Demo results from sample data — not from the team's backend algorithm.</p>}
    </section>
  );
}