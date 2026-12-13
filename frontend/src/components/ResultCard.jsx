import { MapPin } from "lucide-react";

export default function ResultCard({ item, rank }) {
  return (
    <article className="result-row">
      <span className="rank-badge">{String(rank).padStart(2, "0")}</span>
      <span className="result-pin"><MapPin size={17} /></span>
      <div className="result-main">
        <strong>{item.name ?? `Location ${item.id ?? rank}`}</strong>
        <span>lat {Number(item.y).toFixed(5)}, lng {Number(item.x).toFixed(5)}</span>
      </div>
      <div className="distance-value">
        <strong>{Number(item.distance).toFixed(2)}</strong>
        <span>km</span>
      </div>
    </article>
  );
}
