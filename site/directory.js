const cards = Array.from(document.querySelectorAll(".organization-card"), (card) => ({
  card,
  topics: card.dataset.topics.split(" "),
  text: `${card.querySelector(".organization-info").textContent} ${card.dataset.topics}`.toLowerCase(),
  details: card.querySelector("details"),
  repos: Array.from(card.querySelectorAll(".repository-list li"), (item) => ({
    item,
    text: item.textContent.toLowerCase(),
  })),
}));

const query = document.getElementById("query");
const filters = Array.from(document.querySelectorAll("[data-filter]"));
const resultCount = document.getElementById("result-count");
const noResults = document.getElementById("no-results");
let activeTopic = "all";

function renderResults() {
  const terms = query.value.toLowerCase().trim().split(/\s+/).filter(Boolean);
  let visible = 0;

  for (const org of cards) {
    const matchesTopic = activeTopic === "all" || org.topics.includes(activeTopic);
    const matchesOrganization = terms.every((term) => org.text.includes(term));
    let matchingRepos = 0;

    for (const repo of org.repos) {
      const matches = terms.every((term) => org.text.includes(term) || repo.text.includes(term));
      repo.item.hidden = !matches;
      matchingRepos += Number(matches);
    }

    org.card.hidden = !matchesTopic || (!matchesOrganization && matchingRepos === 0);
    visible += Number(!org.card.hidden);

    if (org.details && matchingRepos > 0 && !matchesOrganization && matchesTopic) {
      org.details.open = true;
    }
  }

  resultCount.textContent = `${visible} ${visible === 1 ? "organization" : "organizations"}`;
  noResults.hidden = visible > 0;
}

function setTopic(topic) {
  activeTopic = topic;
  for (const button of filters) {
    button.setAttribute("aria-pressed", String(button.dataset.filter === topic));
  }
  renderResults();
}

query.addEventListener("input", renderResults);
for (const button of filters) {
  button.addEventListener("click", () => setTopic(button.dataset.filter));
}
document.getElementById("clear-filters").addEventListener("click", () => {
  query.value = "";
  setTopic("all");
  query.focus();
});

renderResults();
document.getElementById("directory-search").hidden = false;
document.getElementById("directory-toolbar").hidden = false;
