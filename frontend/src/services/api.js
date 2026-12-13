import { getMockNearest } from "../data/mockData.js";

const API_BASE_URL = (import.meta.env.VITE_API_URL || "http://localhost:8000").replace(/\/$/, "");
// Demo data is used only when VITE_USE_MOCK is explicitly "true".
const USE_MOCK = import.meta.env.VITE_USE_MOCK === "true";

export async function findNearestLocations(payload) {
  if (USE_MOCK) {
    // Small delay makes the loading state visible during UI testing.
    await new Promise((resolve) => setTimeout(resolve, 250));
    return getMockNearest(payload);
  }

  let response;
  try {
    response = await fetch(`${API_BASE_URL}/api/nearest`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });
  } catch {
    throw new Error("Cannot reach the server. Check that the backend is running and VITE_API_URL is correct.");
  }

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
