import { setMessage } from "./api.js";

export async function guard(task) {
  try {
    await task();
  } catch (err) {
    setMessage(`خطأ: ${err.message}`);
  }
}
