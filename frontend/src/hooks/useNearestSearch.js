import { useState } from "react";
import { findNearestLocations } from "../services/api.js";

export function useNearestSearch() {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function search(payload) {
    setLoading(true);
    setError("");
    setData(null);

    try {
      const response = await findNearestLocations(payload);
      setData(response);
      return response;
    } catch (err) {
      setError(err.message || "Something went wrong while searching.");
      return null;
    } finally {
      setLoading(false);
    }
  }

  function reset() {
    setData(null);
    setError("");
    setLoading(false);
  }

  return { data, loading, error, search, reset };
}