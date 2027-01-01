import { byId } from "./api.js";

const GAP = 4;
const EDGE = 9;

function spots(box, size, area) {
  const [left, top, right, bottom] = box.map(
    (side, i) => side * (i % 2 ? area.height : area.width));
  const rows = [top - size.height - GAP, top + GAP * 2,
    bottom - size.height - GAP * 2, bottom + GAP];
  const columns = [right - size.width, left];
  return rows.flatMap((y) => columns.map((x) => ({ x, y })));
}

function inside(spot, size, area) {
  const fit = (value, max) => Math.min(Math.max(value, EDGE), max - EDGE);
  return {
    x: fit(spot.x, area.width - size.width),
    y: fit(spot.y, area.height - size.height),
    ...size,
  };
}

function clash(a, b) {
  return a.x < b.x + b.width + GAP && b.x < a.x + a.width + GAP
    && a.y < b.y + b.height + GAP && b.y < a.y + a.height + GAP;
}

function place(node, area, taken) {
  const size = { width: node.offsetWidth, height: node.offsetHeight };
  const tries = spots(JSON.parse(node.dataset.box), size, area);
  for (let y = EDGE; y < area.height; y += size.height + GAP) {
    tries.push({ x: tries[0].x, y });
  }
  const free = tries.map((spot) => inside(spot, size, area))
    .find((spot) => !taken.some((other) => clash(spot, other)))
    || inside(tries[0], size, area);
  node.style.left = `${free.x}px`;
  node.style.top = `${free.y}px`;
  taken.push(free);
}

export function placeTags() {
  const layer = byId("marks");
  const area = { width: layer.clientWidth, height: layer.clientHeight };
  if (!area.width || !area.height) {
    return;
  }
  const taken = [];
  const tags = [...layer.querySelectorAll(".tag")];
  tags.sort((a, b) => b.classList.contains("on")
    - a.classList.contains("on"));
  tags.forEach((node) => place(node, area, taken));
}
