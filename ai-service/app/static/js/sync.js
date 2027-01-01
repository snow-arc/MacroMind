import { postJson, setMessage } from "./api.js";
import { draw } from "./render.js";
import { meal } from "./state.js";

const queued = new Map();
let chain = Promise.resolve();

function body(id) {
  const { label, answers } = meal.memory.get(id);
  return {
    token: meal.token, food: id, label,
    size: "", pieces: "", cups: "", oil: "", grams: "",
    ...answers, people: meal.people, eaten: meal.eaten,
  };
}

async function send(id, token) {
  queued.delete(`${token}:${id}`);
  if (token !== meal.token) {
    return;
  }
  try {
    const reply = await postJson("estimate", body(id));
    if (token === meal.token) {
      meal.data = reply;
    }
  } finally {
    if (token === meal.token) {
      meal.running -= 1;
      draw();
    }
  }
}

export function estimate(id) {
  const token = meal.token;
  const key = `${token}:${id}`;
  setMessage("");
  if (!queued.has(key)) {
    meal.running += 1;
    const job = chain.then(() => send(id, token));
    chain = job.catch(() => {});
    queued.set(key, job);
  }
  draw();
  return queued.get(key);
}
