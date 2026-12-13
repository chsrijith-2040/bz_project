import { getMockNearest } from "../data/mockData.js";

const API_BASE_URL = (import.meta.env.VITE_API_URL || "http://localhost:5000").replace(/\/$/, "");
const USE_MOCK = import.meta.env.VITE_USE_MOCK !== "false";

export async function findNearestLocations(payload) {
  if (USE_MOCK) {
    // Small delay makes the loading state visible during UI testing.
    await new Promise((resolve) => setTimeout(resolve, 250));
    return getMockNearest(payload);
  }

  const response = await fetch(`${API_BASE_URL}/api/nearest`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });

  const rawBody = await response.text();
  let data;

  try {
    data = rawBody ? JSON.parse(rawBody) : {};
  } catch {
    throw new Error("The server returned an invalid JSON response.");
  }

  if (!response.ok) {
    throw new Error(data.message || data.error || `Request failed (${response.status}).`);
  }

  if (!data || !Array.isArray(data.results)) {
    throw new Error("The API response is missing the expected results array. Check the API contract.");
  }

  return data;
}

export function isMockMode() {
  return USE_MOCK;
}