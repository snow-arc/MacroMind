import { byId } from "./api.js";

export function showPreview(source) {
  const photo = byId("preview");
  photo.onload = () => byId("frame").style.setProperty("--ratio",
    photo.naturalWidth / photo.naturalHeight);
  photo.src = typeof source === "string"
    ? source
    : URL.createObjectURL(source);
  byId("frame").hidden = false;
  byId("hint").hidden = true;
}
