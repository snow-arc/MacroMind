const IMAGE_LINK = /^(https?:\/\/|data:image\/)/;

function linkFrom(transfer) {
  const html = transfer.getData("text/html");
  const img = html
    ? new DOMParser().parseFromString(html, "text/html").querySelector("img")
    : null;
  const lines = [
    img ? img.getAttribute("src") : "",
    ...transfer.getData("text/uri-list").split("\n"),
    ...transfer.getData("text/plain").split("\n"),
  ];
  const hit = lines.map((line) => (line || "").trim())
    .find((line) => IMAGE_LINK.test(line));
  return hit || null;
}

export function imageFrom(transfer) {
  const files = [...(transfer.files || [])];
  const file = files.find((f) => f.type.startsWith("image/"));
  if (file) {
    return file;
  }
  const items = [...(transfer.items || [])];
  const item = items.find(
    (i) => i.kind === "file" && i.type.startsWith("image/"));
  return item ? item.getAsFile() : linkFrom(transfer);
}

export async function resolve(source) {
  if (typeof source === "string" && source.startsWith("data:")) {
    const res = await fetch(source);
    return res.blob();
  }
  return source;
}
