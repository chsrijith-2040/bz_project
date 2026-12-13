import { MapPin, Github } from "lucide-react";

export default function Header() {
  return (
    <header className="topbar">
      <a className="brand" href="#home" aria-label="NearestPlaceFinder home">
        <span className="brand-mark"><MapPin size={20} /></span>
        <span>Nearest<span className="brand-accent">Place</span>Finder</span>
      </a>
      <nav className="nav-links" aria-label="Main navigation">
        <a href="#search">Search</a>
        <a href="#performance">Performance</a>
        <a href="#about">About</a>
      </nav>
      <span className="topbar-tag"><span className="status-dot" /> Academic project</span>
    </header>
  );
}