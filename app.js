const state = { stories: [], category: "全部" };
const digest = document.querySelector("#digest");
const template = document.querySelector("#story-template");

function formatDate(value) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "今日";
  return new Intl.DateTimeFormat("zh-CN", {
    year: "numeric", month: "long", day: "numeric", weekday: "long",
  }).format(date);
}

function render() {
  digest.replaceChildren();
  const stories = state.category === "全部"
    ? state.stories
    : state.stories.filter((story) => story.category === state.category);

  if (!stories.length) {
    const empty = document.createElement("div");
    empty.className = "empty";
    empty.textContent = "这个分类今天还没有内容";
    digest.append(empty);
    return;
  }

  for (const story of stories) {
    const node = template.content.cloneNode(true);
    node.querySelector(".category").textContent = story.category;
    node.querySelector(".time").textContent = story.time || "";
    node.querySelector(".story-title").textContent = story.title;
    node.querySelector(".story-summary").textContent = story.summary;
    node.querySelector(".source").textContent = story.source;
    const link = node.querySelector(".read-more");
    link.href = story.url;
    digest.append(node);
  }
}

async function loadReport() {
  digest.innerHTML = '<div class="empty">正在加载今日日报…</div>';
  try {
    const response = await fetch(`data/today.json?ts=${Date.now()}`, { cache: "no-store" });
    if (!response.ok) throw new Error("日报读取失败");
    const report = await response.json();
    state.stories = report.stories || [];
    document.querySelector("#report-date").textContent = formatDate(report.date);
    document.querySelector("#story-count").textContent = `${state.stories.length} 条精选`;
    document.querySelector("#updated-at").textContent = report.updatedAt ? `更新于 ${report.updatedAt}` : "自动更新";
    render();
  } catch (error) {
    digest.innerHTML = '<div class="empty">日报暂时无法读取，请稍后刷新</div>';
    console.error(error);
  }
}

document.querySelectorAll(".filter").forEach((button) => {
  button.addEventListener("click", () => {
    document.querySelectorAll(".filter").forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    state.category = button.dataset.category;
    render();
  });
});

document.querySelector("#refresh").addEventListener("click", loadReport);
loadReport();

if ("serviceWorker" in navigator) {
  window.addEventListener("load", () => navigator.serviceWorker.register("sw.js"));
}
