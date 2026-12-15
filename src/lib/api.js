const BASE = process.env.REACT_APP_API_URL || "http://localhost:8000";
async function apiFetch(path, options = {}) {
  const res = await fetch(`${BASE}${path}`, { headers: { "Content-Type": "application/json" }, ...options });
  if (!res.ok) throw new Error(`API ${res.status}: ${await res.text()}`);
  return res.json();
}
export const listProducts = () => apiFetch("/products");
export const checkout = (items, customer) => apiFetch("/orders", { method: "POST", body: JSON.stringify({ items, customer }) });
