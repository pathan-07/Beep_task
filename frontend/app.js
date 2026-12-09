// Set this to the deployed API origin when the static page and API are separate.
const API_BASE_URL = "";

const jobList = document.querySelector("#job-list");
const cityFilter = document.querySelector("#city-filter");
const roleSearch = document.querySelector("#role-search");
const resultCount = document.querySelector("#result-count");
const emptyState = document.querySelector("#empty-state");
const feedStatus = document.querySelector("#feed-status");

let allJobs = [];
let apiAvailable = false;
let requestNumber = 0;

function normalized(value) {
  return String(value ?? "").trim().toLocaleLowerCase();
}

function formatDate(value) {
  if (!value) return "";
  const date = new Date(`${value}T00:00:00`);
  return Number.isNaN(date.getTime())
    ? ""
    : new Intl.DateTimeFormat(undefined, { month: "short", day: "numeric" }).format(date);
}

function makeTag(text, extraClass = "") {
  const tag = document.createElement("span");
  tag.className = `job-tag ${extraClass}`.trim();
  tag.textContent = text;
  return tag;
}

function render(jobs) {
  jobList.replaceChildren();
  resultCount.textContent = `${jobs.length} ${jobs.length === 1 ? "role" : "roles"}`;
  emptyState.hidden = jobs.length !== 0;

  for (const job of jobs) {
    const card = document.createElement("article");
    card.className = "job-card";

    const main = document.createElement("div");
    main.className = "job-main";
    const title = document.createElement("h3");
    title.className = "job-title";
    title.textContent = job.title || job.role || "Untitled role";
    const company = document.createElement("p");
    company.className = "job-company";
    company.textContent = job.company || "Company not listed";
    const details = document.createElement("div");
    details.className = "job-details";
    if (job.city) details.append(makeTag(job.city, "location"));
    if (job.experience) details.append(makeTag(job.experience));
    const date = formatDate(job.posted_on);
    if (date) details.append(makeTag(`Posted ${date}`));
    main.append(title, company, details);

    const link = document.createElement("a");
    link.className = "apply-link";
    link.textContent = "View role";
    if (typeof job.url === "string" && /^https?:\/\//i.test(job.url)) {
      link.href = job.url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
    } else {
      link.href = "#";
      link.setAttribute("aria-disabled", "true");
      link.addEventListener("click", event => event.preventDefault());
    }

    card.append(main, link);
    jobList.append(card);
  }
}

function filterLocally() {
  const city = normalized(cityFilter.value);
  const query = normalized(roleSearch.value);
  const results = allJobs.filter(job =>
    (!city || normalized(job.city) === city)
    && (!query || normalized(job.title || job.role).includes(query))
  );
  render(results);
}

async function updateResults() {
  const currentRequest = ++requestNumber;
  if (!apiAvailable) {
    filterLocally();
    return;
  }

  const params = new URLSearchParams({ fresher_only: "true" });
  if (cityFilter.value) params.set("city", cityFilter.value);
  if (roleSearch.value.trim()) params.set("q", roleSearch.value.trim());

  try {
    const response = await fetch(`${API_BASE_URL}/jobs?${params}`);
    if (!response.ok || !response.headers.get("content-type")?.includes("application/json")) {
      throw new Error("The jobs endpoint did not return JSON.");
    }
    const jobs = await response.json();
    if (currentRequest === requestNumber) render(Array.isArray(jobs) ? jobs : []);
  } catch {
    if (currentRequest === requestNumber) {
      apiAvailable = false;
      feedStatus.hidden = false;
      feedStatus.textContent = "The live feed is unavailable, so these saved roles are shown instead.";
      filterLocally();
    }
  }
}

async function start() {
  try {
    const response = await fetch(`${API_BASE_URL}/jobs?fresher_only=true`);
    if (!response.ok || !response.headers.get("content-type")?.includes("application/json")) {
      throw new Error("The jobs endpoint did not return JSON.");
    }
    const jobs = await response.json();
    if (!Array.isArray(jobs)) throw new Error("The jobs endpoint returned invalid data.");
    allJobs = jobs;
    apiAvailable = true;
  } catch {
    try {
      const response = await fetch("jobs.json");
      if (!response.ok) throw new Error("The saved jobs feed could not be loaded.");
      const jobs = await response.json();
      if (!Array.isArray(jobs)) throw new Error("The saved jobs feed is invalid.");
      allJobs = jobs;
      feedStatus.hidden = false;
      feedStatus.textContent = "Showing the saved fresher feed.";
    } catch (error) {
      resultCount.textContent = "Feed unavailable";
      jobList.replaceChildren();
      feedStatus.hidden = false;
      feedStatus.textContent = error.message;
      return;
    }
  }

  const cities = [...new Set(allJobs.map(job => job.city).filter(Boolean))]
    .sort((a, b) => a.localeCompare(b));
  for (const city of cities) {
    const option = document.createElement("option");
    option.value = city;
    option.textContent = city;
    cityFilter.append(option);
  }
  filterLocally();
}

let debounceTimer;
roleSearch.addEventListener("input", () => {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(updateResults, 250);
});
cityFilter.addEventListener("change", updateResults);

start();
