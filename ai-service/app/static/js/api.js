export function byId(id) {
  return document.getElementById(id);
}

export function setMessage(text) {
  byId("message").textContent = text;
}

export async function api(path, options) {
  const res = await fetch(path, options);
  const body = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(body.detail || res.statusText);
  }
  return body;
}
