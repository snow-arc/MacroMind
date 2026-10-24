import { byId } from "./api.js";

const KIND = {
  exact: "من قاعدة USDA",
  recipe: "محسوب من الوصفة",
  proxy: "تقريبي من طبق مشابه",
};

function render(info, grams) {
  const part = grams / 100;
  byId("nut-grams").textContent = grams;
  byId("nut-kcal").textContent = Math.round(info.per100.kcal * part);
  byId("nut-protein").textContent = (info.per100.protein * part).toFixed(1);
  byId("nut-carbs").textContent = (info.per100.carbs * part).toFixed(1);
  byId("nut-fat").textContent = (info.per100.fat * part).toFixed(1);
}

export function showNutrition(info, name) {
  byId("nutrition").hidden = !info;
  byId("nut-missing").hidden = Boolean(info);
  if (!info) {
    return;
  }
  const slider = byId("nut-slider");
  byId("nut-title").textContent = name;
  byId("nut-kind").textContent = KIND[info.kind] || "";
  slider.value = info.serving_g;
  slider.oninput = () => render(info, Number(slider.value));
  render(info, info.serving_g);
}
