"use strict";

const terms = window.lexicon;
const root = document.documentElement;
const inspector = document.getElementById("inspector");
const back = document.getElementById("word-back");
const close = document.getElementById("word-close");
const details = document.getElementById("word-details");
const record = document.getElementById("word-record");
const find = document.getElementById("search-word");
const rooms = document.getElementById("search-room");
const history = [];
let focusBeforeLookup;

function room() {
  return root.dataset.room || rooms?.value || "";
}

function groupsFor(scope) {
  return [scope, ...(window.lexiconImports[scope] || [])];
}

function recordURL(word) {
  const query = room() ? "?room=" + encodeURIComponent(room()) : "";
  return root.dataset.dictionary + query + "#" + terms[word].key;
}

function wordLink(word) {
  const link = document.createElement("a");
  link.href = recordURL(word);
  link.dataset.word = word;
  link.className = "word";
  link.textContent = terms[word].label;
  return link;
}

function line(definition) {
  const row = document.createElement("p");
  row.className = "definition";
  for (const word of definition.body) {
    const link = wordLink(word);
    if (row.children.length && !".,;:?!".split("").includes(link.textContent)) row.append(" ");
    row.append(link);
  }
  if (!row.children.length) row.textContent = "Starting mark";
  if (definition.scope) {
    const tag = document.createElement("span");
    tag.className = "scope";
    tag.textContent = "@ " + definition.scope;
    row.append(" ", tag);
  }
  return row;
}

function showWord(focus) {
  const word = history[history.length - 1];
  const term = terms[word];
  const heading = document.createElement("h2");
  heading.textContent = term.label;
  heading.tabIndex = -1;
  const current = room();
  const visibleGroups = groupsFor(current);
  const other = document.createElement("details");
  const summary = document.createElement("summary");
  summary.textContent = "Other contexts";
  other.append(summary);
  details.replaceChildren(heading);
  for (const definition of term.definitions) {
    const matchesRoom = !current || !definition.scope || visibleGroups.includes(definition.group);
    (matchesRoom ? details : other).append(line(definition));
  }
  if (other.children.length > 1) details.append(other);
  back.disabled = history.length < 2;
  record.href = recordURL(word);
  inspector.hidden = false;
  if (focus) heading.focus();
}

function closeLookup(restore) {
  history.length = 0;
  inspector.hidden = true;
  if (restore) focusBeforeLookup?.focus();
}

document.addEventListener("click", event => {
  const link = event.target.closest("a[data-word]");
  if (!link || event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault();
  if (inspector.hidden) focusBeforeLookup = link;
  if (history[history.length - 1] !== link.dataset.word) history.push(link.dataset.word);
  showWord(event.detail === 0);
});
back.addEventListener("click", () => {
  if (history.length < 2) return;
  history.pop();
  showWord(true);
});
close.addEventListener("click", () => closeLookup(true));
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && !inspector.hidden) closeLookup(true);
});

if (find) {
  const filters = find.closest(".filters");
  const message = document.getElementById("search-state");
  const entries = [...document.querySelectorAll(".entry")];
  const contexts = [...document.querySelectorAll(".entry .definition[data-group]")];
  const selected = new URLSearchParams(location.search).get("room");
  if (selected && [...rooms.options].some(option => option.value === selected)) rooms.value = selected;

  function filter() {
    const query = find.value.trim().toLowerCase();
    const scope = rooms.value;
    const visibleGroups = groupsFor(scope);
    let shown = 0;
    for (const entry of entries) {
      const visible = (!scope || entry.dataset.scopes.split(" ").includes(scope)) &&
        (!query || entry.dataset.search.includes(query));
      entry.hidden = !visible;
      if (visible) shown++;
    }
    for (const line of contexts) line.hidden = Boolean(scope && !visibleGroups.includes(line.dataset.group));
    message.hidden = !(query || scope);
    message.textContent = shown ? shown + (shown === 1 ? " word" : " words") : "No matching words";
  }

  function revealEntry() {
    const entry = document.getElementById(location.hash.slice(1));
    if (!entry?.hidden) return;
    find.value = "";
    if (rooms.value && !entry.dataset.scopes.split(" ").includes(rooms.value)) rooms.value = "";
    filter();
    entry.scrollIntoView();
  }

  find.addEventListener("input", filter);
  rooms.addEventListener("change", filter);
  window.addEventListener("hashchange", revealEntry);
  record.addEventListener("click", () => {
    if (!terms[history[history.length - 1]]) return;
    const entry = document.getElementById(terms[history[history.length - 1]].key);
    if (entry?.hidden) {
      find.value = "";
      filter();
    }
    closeLookup(false);
  });
  filters.hidden = false;
  filter();
  revealEntry();
}
