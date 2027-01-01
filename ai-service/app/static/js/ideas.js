import { el } from "./dom.js";

const SHARES = { 1: "", 0.75: "ثلاثة أرباع حصة", 0.5: "نصف حصة" };

export function ideaCard(card) {
  const names = card.foods.map((food) => food.name).join(" + ");
  const notes = [SHARES[card.share] ?? "", card.note].filter(Boolean);
  const values = `بروتين ${Math.round(card.protein)} · كارب ` +
    `${Math.round(card.carbs)} · دهون ${Math.round(card.fat)}`;
  return el("div", "idea",
    el("b", "", names),
    el("span", "kcal", `${Math.round(card.kcal)} سعرة`),
    el("small", "", [values, ...notes].join(" · ")));
}
