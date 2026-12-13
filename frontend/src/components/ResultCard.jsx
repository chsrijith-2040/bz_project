import { MapPin } from "lucide-react";

export default function ResultCard({ item, rank }) {
  return (
    <article className="result-row">
      <span className="rank-badge">{String(rank).padStart(2, "0")}</span>
      <span className="result-pin"><MapPin size={17} /></span>
      <div className="result-main">
        <strong>Location {item.id ?? item.name ?? rank}</strong>
        <span>({item.x}, {item.y})</span>
      </div>
      <div className="distance-value">
        <strong>{Number(item.distance).toFixed(2)}</strong>
        <span>distance</span>
      </div>
    </article>
  );
}