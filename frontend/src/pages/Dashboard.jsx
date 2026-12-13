import { useState } from "react";
import { ArrowDownRight, ArrowUpRight, MapPinned, Zap } from "lucide-react";
import Header from "../components/Header.jsx";
import SearchForm from "../components/SearchForm.jsx";
import ResultsList from "../components/ResultsList.jsx";
import PerformancePanel from "../components/PerformancePanel.jsx";
import CoordinateVisualization from "../components/CoordinateVisualization.jsx";
import LoadingState from "../components/LoadingState.jsx";
import ErrorMessage from "../components/ErrorMessage.jsx";
import { useNearestSearch } from "../hooks/useNearestSearch.js";
import { isMockMode } from "../services/api.js";

const initialValues = { x: "78.45", y: "17.40", k: "5", method: "grid" };

export default function Dashboard() {
  const [values, setValues] = useState(initialValues);
  const { data, loading, error, search, reset } = useNearestSearch();

  function updateValue(key, value) {
    setValues((current) => ({ ...current, [key]: value }));
  }

  async function handleSubmit(event) {
    event.preventDefault();
    const x = Number(values.x);
    const y = Number(values.y);
    const k = Number(values.k);

    if (values.x.trim() === "" || values.y.trim() === "" || !Number.isFinite(x) || !Number.isFinite(y)) {
      return;
    }
    if (values.k.trim() === "" || !Number.isInteger(k) || k <= 0) return;

    await search({
      query: { x, y },
      k,
      method: values.method
    });
  }

  function handleReset() {
    setValues(initialValues);
    reset();
  }

  const validationMessage = (
    values.x.trim() === "" || values.y.trim() === "" ||
    !Number.isFinite(Number(values.x)) || !Number.isFinite(Number(values.y))
  ) ? "Enter valid numeric values for both coordinates."
    : (values.k.trim() === "" || !Number.isInteger(Number(values.k)) || Number(values.k) <= 0)
      ? "K must be a positive whole number." : "";

  return (
    <div id="home">
      <Header />
      <main className="page-shell">
        <section className="hero">
          <div className="hero-copy">
            <span className="hero-kicker"><span className="status-dot" /> SPATIAL SEARCH DEMONSTRATION</span>
            <h1>Find the <span>nearest places.</span><br />Understand the performance.</h1>
            <p>Explore K-nearest-location search and compare a grid-based spatial index with a traditional linear scan.</p>
            <div className="hero-points">
              <span><MapPinned size={16} /> Coordinate-based search</span>
              <span><Zap size={16} /> Algorithm comparison</span>
            </div>
          </div>
          <div className="hero-art" aria-hidden="true">
            <div className="orbit orbit-one" /><div className="orbit orbit-two" />
            <div className="hero-center"><MapPinned size={34} /></div>
            <span className="map-node node-a" /><span className="map-node node-b" /><span className="map-node node-c" /><span className="map-node node-d" />
            <span className="hero-coordinate coord-a">X: 03 / Y: 04</span>
            <span className="hero-coordinate coord-b">X: 09 / Y: 09</span>
          </div>
        </section>

        <div className="mode-banner">
          <span className={`mode-indicator ${isMockMode() ? "mock" : "live"}`} />
          <div><strong>{isMockMode() ? "Demo mode is active" : "Backend mode is active"}</strong><span>{isMockMode() ? "Sample locations are being used. Connect your team's API when ready." : "Requests are sent to the configured backend."}</span></div>
          <span className="mode-label">{isMockMode() ? "MOCK DATA" : "LIVE API"}</span>
        </div>

        <section className="workspace" id="search">
          <div className="workspace-left">
            <SearchForm values={values} onChange={updateValue} onSubmit={handleSubmit} onReset={handleReset} loading={loading} />
            {validationMessage && <p className="validation-hint">{validationMessage}</p>}
            <ErrorMessage message={error} />
            {loading && <LoadingState />}
            <ResultsList data={data} />
          </div>
          <div className="workspace-right">
            <CoordinateVisualization query={values} data={data} />
            <PerformancePanel data={data} />
          </div>
        </section>

        <section className="about-section" id="about">
          <div>
            <p className="eyebrow">ABOUT THE PROJECT</p>
            <h2>Two approaches. One nearest-neighbour problem.</h2>
            <p className="muted">NearestPlaceFinder is an academic project that explores how spatial indexing can reduce unnecessary distance calculations while preserving exact nearest-neighbour results.</p>
          </div>
          <div className="approach-cards">
            <article className="approach-card"><span className="approach-number">01</span><h3>Naive linear search</h3><p>Checks every location against the query point. It provides a straightforward baseline for correctness and performance comparison.</p><span className="complexity">O(n) distance checks</span></article>
            <article className="approach-card"><span className="approach-number">02</span><h3>Grid-based search</h3><p>Organizes points into spatial cells and examines relevant nearby cells. Exact search needs a valid stopping condition.</p><span className="complexity">Data and cell-size dependent</span></article>
          </div>
        </section>
      </main>
      <footer className="footer"><span>© 2026 NearestPlaceFinder</span><span>Built for an academic project · React + Vite</span></footer>
    </div>
  );
}