const LIKELY = 0.3;

export const meal = {
  token: null,
  data: null,
  chosen: null,
  people: "",
  eaten: "",
  role: "admin",
  told: {},
  running: 0,
  where: false,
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

export function guessOf(food) {
  if (isSure(food)) {
    return food.name;
  }
  const [first] = food.predictions;
  return first.confidence >= LIKELY ? `${first.name}؟` : "";
}

export function titleOf(food) {
  return guessOf(food) || "طعام لا أعرف اسمه";
}
