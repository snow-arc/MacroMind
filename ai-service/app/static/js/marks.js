import { byId } from "./api.js";
import { button, el } from "./dom.js";
import { placeTags } from "./tags.js";
import { guessOf, meal, titleOf } from "./state.js";
import { whereLayer } from "./where.js";

function area(food) {
  const [left, top, right, bottom] = food.box;
  return (right - left) * (bottom - top);
}

function frame(food, box, on, onChoose) {
  const node = button(on ? "mark on" : "mark", `mark-${food.id}`,
    () => onChoose(food.id));
  const [left, top, right, bottom] = box.map((side) => side * 100);
  Object.assign(node.style, {
    left: `${left}%`, top: `${top}%`,
    width: `${right - left}%`, height: `${bottom - top}%`,
  });
  node.setAttribute("aria-label", titleOf(food));
  node.setAttribute("aria-pressed", on);
  return node;
}

function tag(food, on, onChoose) {
  const node = el("span", on ? "tag on" : "tag",
    guessOf(food) || "؟");
  node.dataset.box = JSON.stringify(food.box);
  node.addEventListener("click", () => onChoose(food.id));
  return node;
}

function spots(food, on) {
  return (food.spots || []).map(([left, top]) => {
    const node = el("i", on ? "spot on" : "spot");
    Object.assign(node.style, { left: `${left * 100}%`, top: `${top * 100}%` });
    return node;
  });
}

export function drawMarks(foods, chosen, onChoose) {
  const layer = byId("marks");
  const boxed = foods.filter((food) => food.box)
    .sort((a, b) => area(b) - area(a));
  layer.classList.toggle("fresh", !layer.childElementCount);
  layer.replaceChildren(
    ...whereLayer(foods.find((food) => food.id === chosen), meal.where),
    ...boxed.flatMap((food) => (food.boxes || [food.box]).map(
      (box) => frame(food, box, food.id === chosen, onChoose))),
    ...boxed.flatMap((food) => spots(food, food.id === chosen)),
    ...boxed.map((food) => tag(food, food.id === chosen, onChoose)));
  placeTags();
}

export function watchMarks() {
  new ResizeObserver(placeTags).observe(byId("frame"));
}
