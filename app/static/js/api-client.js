/**
 * Minimal fetch wrapper for FitTrack's JSON API.
 * Centralizes JSON headers, error parsing, and credential handling so every
 * page that talks to /api/v1/* does it the same way.
 */
const ApiClient = (() => {
  async function request(path, { method = "GET", body = null } = {}) {
    const opts = {
      method,
      headers: { "Content-Type": "application/json" },
      credentials: "same-origin",
    };
    if (body !== null) opts.body = JSON.stringify(body);

    const res = await fetch(path, opts);
    let data = null;
    try {
      data = await res.json();
    } catch (_) {
      // No JSON body (e.g. 204) — that's fine.
    }

    if (!res.ok) {
      const message = (data && data.error) || `Request failed (${res.status})`;
      throw new Error(message);
    }
    return data;
  }

  return {
    get: (path) => request(path),
    post: (path, body) => request(path, { method: "POST", body }),
    del: (path) => request(path, { method: "DELETE" }),
  };
})();
