export const sampleLocations = [
  { id: "W", x: 1, y: 1 },
  { id: "X", x: 3, y: 4 },
  { id: "Y", x: 7, y: 2 },
  { id: "Z", x: 9, y: 9 },
  { id: "Q", x: 12, y: 1 }
];

// This is demo-only sample behavior, not the team's grid-search implementation.
export function getMockNearest({ query, k, method }) {
  const results = sampleLocations
    .map((point) => ({
      ...point,
      distance: Math.hypot(point.x - query.x, point.y - query.y)
    }))
    .sort((a, b) => a.distance - b.distance)
    .slice(0, k)
    .map((point) => ({ ...point, distance: Number(point.distance.toFixed(2)) }));

  return {
    success: true,
    method,
    results,
    totalLocations: sampleLocations.length,
    // Deliberately omit timing and calculation counts: these are not measured backend metrics.
    demo: true
  };
}