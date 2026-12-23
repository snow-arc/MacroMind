import { byId } from "./api.js";

export function showPreview(source) {
  const photo = byId("preview");
  showBox(null);
  photo.onload = () => byId("frame").style.setProperty("--ratio",
    photo.naturalWidth / photo.naturalHeight);
  photo.src = typeof source === "string"
    ? source
    : URL.createObjectURL(source);
  photo.hidden = false;
  byId("hint").hidden = true;
}

export function showBox(place, name) {
  const box = byId("box");
  box.hidden = !place;
  if (!place) {
    return;
  }
  const [left, top, right, bottom] = place.map((side) => side * 100);
  box.style.inset =
    `${top}% ${100 - right}% ${100 - bottom}% ${left}%`;
  box.classList.toggle("inside", top < 12);
  box.classList.toggle("left", right < 50);
  byId("box-name").textContent = name;
}
