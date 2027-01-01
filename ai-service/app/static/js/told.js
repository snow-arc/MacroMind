import { meal } from "./state.js";

const PARTS = ["size", "cups", "oil"];

function named(text) {
  return new Map((text || "").split(",").filter(Boolean)
    .map((part) => part.split("=")));
}

export function keepTold(told) {
  const names = named(told.foods);
  const foods = meal.data.foods;
  const [first] = names.keys();
  const main = first ? foods.find((food) => food.label === first) : foods[0];
  meal.people = told.people || "";
  const seen = new Set();
  foods.forEach((food) => {
    const { answers } = meal.memory.get(food.id);
    if (food === main) {
      PARTS.filter((part) => told[part])
        .forEach((part) => { answers[part] = told[part]; });
    }
    if (names.get(food.label) && !seen.has(food.label)) {
      answers.pieces = names.get(food.label);
    }
    seen.add(food.label);
  });
}
