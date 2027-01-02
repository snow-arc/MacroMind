import { button, el } from "./dom.js";
import { COLOURS } from "./where.js";

const FROM = 1;

function row(part, most) {
  const bar = el("i", "level");
  bar.style.width = `${Math.max(4, 100 * part.grams / most)}%`;
  bar.style.background = COLOURS[part.part] || "#c9b79c";
  const protein = part.protein >= FROM
    ? [el("small", "", `بروتين ${Math.round(part.protein)} غ`)] : [];
  return el("li", "", el("span", "", part.name), el("div", "line", bar),
    el("b", "", `${part.grams} غ`), ...protein);
}

export function insideMeal(data) {
  const mine = data.total.per_person.grams / Math.max(data.total.grams, 1);
  const parts = new Map();
  data.foods.flatMap((food) => food.inside || []).forEach((part) => {
    const sum = parts.get(part.name) || { grams: 0, protein: 0 };
    parts.set(part.name, {
      part: part.part, name: part.name,
      grams: sum.grams + mine * part.grams,
      protein: sum.protein + mine * part.protein,
    });
  });
  return [...parts.values()].slice(0, 24);
}

export function inside(food, on, onWhere) {
  const parts = food.inside || [];
  if (parts.length < 2) {
    return [];
  }
  const most = Math.max(...parts.map((part) => part.grams));
  const show = button(on ? "pick on" : "pick", "where", onWhere,
    on ? "أخفِ الألوان" : "لوّنها على الصورة");
  show.setAttribute("aria-pressed", on);
  const head = el("div", "inside-head", el("h3", "", "ما بداخل الطبق"),
    ...(food.where?.length ? [show] : []));
  return [el("div", "inside", head,
    el("ul", "", ...parts.map((part) => row(part, most))))];
}
