const debounce = (fn, delay = 250) => {
  let timer;
  return (...args) => {
    clearTimeout(timer);
    timer = setTimeout(() => fn(...args), delay);
  };
};

const endpoints = {
  tole: "/api/autocomplete/tole",
  municipality: "/api/autocomplete/municipality",
  ward: "/api/autocomplete/ward",
  address: "/api/autocomplete/address",
  person: "/api/autocomplete/person"
};

const buildUrl = (path, queryParams) => {
  const url = new URL(path, window.location.origin);
  Object.entries(queryParams).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== "") {
      url.searchParams.set(key, value);
    }
  });
  return url;
};

const renderSuggestions = (containerId, items) => {
  const container = document.getElementById(containerId);
  container.innerHTML = "";

  if (!items || items.length === 0) {
    const empty = document.createElement("li");
    empty.textContent = "No suggestions found.";
    empty.classList.add("empty");
    container.appendChild(empty);
    return;
  }
  const fieldType = containerId.replace("Suggestions", "");

  const getMetaText = (type, src) => {
    if (!src) return "";
    switch (type) {
      case "tole":
        return src.postal_code || "";
      case "municipality":
        return [src.type, src.population ? `pop ${src.population}` : null].filter(Boolean).join(" • ");
      case "ward":
        return [src.ward_number ? `Ward ${src.ward_number}` : null, src.name_local_en].filter(Boolean).join(" • ");
      case "address":
        return [src.postal_code, src.municipality_name].filter(Boolean).join(" • ");
      case "person":
        return [src.gender, src.name_frequency].filter(Boolean).join(" • ");
      default:
        return "";
    }
  };

  items.forEach((item) => {
    const li = document.createElement("li");
    const text = document.createElement("strong");
    text.textContent = item.text;
    li.appendChild(text);

    const metaText = getMetaText(fieldType, item.source || {});
    if (metaText) {
      const metadata = document.createElement("span");
      metadata.textContent = metaText;
      li.appendChild(metadata);
    }

    li.addEventListener("click", () => {
      const input = document.getElementById(`${fieldType}Input`);
      if (input) input.value = item.text;
      container.innerHTML = "";
    });
    container.appendChild(li);
  });
};

const fetchSuggestions = async (type, query) => {
  if (!query) {
    renderSuggestions(`${type}Suggestions`, []);
    return;
  }

  const url = buildUrl(endpoints[type], { q: query, limit: 8 });
  try {
    const response = await fetch(url);
    const data = await response.json();
    renderSuggestions(`${type}Suggestions`, data.suggestions || []);
  } catch (error) {
    console.error("Fetch failed:", error);
  }
};

const wireInput = (id, type) => {
  const input = document.getElementById(id);
  input.addEventListener("input", debounce((event) => {
    fetchSuggestions(type, event.target.value.trim());
  }, 180));
};

wireInput("toleInput", "tole");
wireInput("municipalityInput", "municipality");
wireInput("wardInput", "ward");
wireInput("addressInput", "address");
wireInput("personInput", "person");
