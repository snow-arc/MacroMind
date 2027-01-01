export const meal = {
  token: null,
  data: null,
  chosen: null,
  people: "",
  eaten: "",
  role: "admin",
  told: {},
  running: 0,
  first: new Map(),
  memory: new Map(),
};

export function startMeal(data) {
  meal.token = data.token;
  meal.data = data;
  meal.people = "";
  meal.eaten = "";
  meal.running = 0;
  meal.chosen = data.foods.length ? data.foods[0].id : null;
  meal.first = new Map(data.foods.map((food) => [food.id, food]));
  meal.memory = new Map(data.foods.map((food) => [food.id,
    { label: null, named: false, taught: false, answers: {} }]));
}

export function clearMeal() {
  meal.token = null;
  meal.data = null;
}

export function chosenFood() {
  return meal.data?.foods.find((food) => food.id === meal.chosen);
}

export function isSure(food) {
  return meal.memory.get(food.id).named || food.confident;
}

export function titleOf(food) {
  return isSure(food) ? food.name : "طعام لا أعرف اسمه";
}
