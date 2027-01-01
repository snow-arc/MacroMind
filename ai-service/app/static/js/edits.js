import { postJson, setMessage } from "./api.js";
import { draw } from "./render.js";
import { chosenFood, meal } from "./state.js";
import { estimate } from "./sync.js";
import { showStats } from "./view.js";

export function choose(id) {
  meal.chosen = id;
  draw();
}

export function answer(field, value) {
  const food = chosenFood();
  meal.memory.get(food.id).answers[field] = value;
  return estimate(food.id);
}

export function setPeople(value) {
  meal.people = value;
  return estimate(chosenFood().id);
}

async function teach(id, label, shown) {
  const token = meal.token;
  const memory = meal.memory.get(id);
  if (memory.taught) {
    return;
  }
  memory.taught = true;
  const data = await postJson("feedback", { token, food: id, label });
  if (token !== meal.token || !meal.data.total) {
    return;
  }
  if (meal.role === "guest") {
    setMessage("شكراً! ستُراجَع إجابتك قبل أن يتعلّم منها");
    return;
  }
  showStats(data);
  setMessage(label === "not_food"
    ? "حُفظ أنه ليس طعاماً"
    : `حُفظت باسم ${shown || data.name}`);
}

export async function rename(label, shown) {
  const food = chosenFood();
  if (!food || !label.trim()) {
    return;
  }
  const token = meal.token;
  const memory = meal.memory.get(food.id);
  const before = { ...memory };
  Object.assign(memory, { label: label.trim(), answers: {} });
  try {
    await estimate(food.id);
  } catch (err) {
    Object.assign(memory, before);
    draw();
    throw err;
  }
  if (token === meal.token) {
    memory.named = true;
    draw();
    await teach(food.id, memory.label, shown);
  }
}

async function change(food, { old, label, answers }) {
  const { people, eaten, ...amounts } = answers;
  meal.chosen = food.id;
  if (label !== old) {
    await rename(label, "");
  }
  Object.assign(meal.memory.get(food.id).answers, amounts);
  meal.people = people || meal.people;
  meal.eaten = eaten || meal.eaten;
  if (Object.keys(answers).length) {
    await estimate(food.id);
  }
}

export async function applyChanges(changes) {
  let done = false;
  for (const one of changes) {
    const food = meal.data?.foods.find((seen) => seen.label === one.old);
    if (food) {
      await change(food, one);
      done = true;
    }
  }
  return done;
}
