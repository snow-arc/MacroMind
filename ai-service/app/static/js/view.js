import { byId } from "./api.js";

export function showStats(stats) {
  byId("score").hidden = stats.score === null;
  byId("score-value").textContent = `${stats.score}%`;
  byId("score").title = `أصاب في ${stats.correct} من ${stats.new} صورة`
    + " منذ آخر تعلّم";
  byId("new-count").textContent = (stats.new || 0) +
    (stats.new_weights || 0);
  const list = byId("classes");
  list.replaceChildren(...stats.classes.map((name) => new Option(name)));
}

export function showAdmin(stats, url) {
  const share = byId("share");
  byId("admin").hidden = false;
  byId("queued").textContent = stats.queued;
  share.disabled = !url;
  share.title = url || "الرابط غير متاح الآن";
  share.onclick = () => navigator.clipboard.writeText(url)
    .then(() => { byId("share-state").textContent = "نُسخ"; });
}
