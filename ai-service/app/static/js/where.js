import { el } from "./dom.js";

export const COLOURS = {
  meat: "#d64541", chicken: "#f0876a", fish: "#3d9be0", egg: "#ffe9a8",
  grain: "#f4c63d", bread: "#c98d48", pasta: "#f29b3f", potato: "#cfc05a",
  vegetables: "#2fae62", fruit: "#9a55dd", legumes: "#8f6b3c",
  nuts: "#7d4d2c", dairy: "#cdd9f2", sweets: "#ea72b2", sauce: "#e5622c",
  drink: "#55c6ee", sugar: "#eadfd0", oil: "#d7c04a",
};

function paint(map) {
  const canvas = el("canvas", "where");
  canvas.width = map.side;
  canvas.height = map.side;
  const pen = canvas.getContext("2d");
  map.cells.forEach((part, place) => {
    if (COLOURS[part]) {
      pen.fillStyle = COLOURS[part];
      pen.fillRect(place % map.side, Math.floor(place / map.side), 1, 1);
    }
  });
  const [left, top, right, bottom] = map.box.map((side) => side * 100);
  Object.assign(canvas.style, {
    left: `${left}%`, top: `${top}%`,
    width: `${right - left}%`, height: `${bottom - top}%`,
  });
  return canvas;
}

export function whereLayer(food, on) {
  return on && food ? (food.where || []).map(paint) : [];
}
