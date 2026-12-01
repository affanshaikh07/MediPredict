/**
 * MediPredict Symptom Checker interactive controller.
 * Connects form inputs, autocomplete suggestions, symptom chips, quick-pick pills,
 * Fetch API POST /predict calls, loading states, error banners, and reset actions.
 */
(function () {
  "use strict";

  const form = document.getElementById("symptom-form");
  const input = document.getElementById("symptom-input");
  const addChipBtn = document.getElementById("add-chip-btn");
  const suggestionsList = document.getElementById("symptom-suggestions");
  const chipsHeader = document.getElementById("chips-header");
  const chipsContainer = document.getElementById("selected-chips");
  const clearChipsBtn = document.getElementById("clear-chips-btn");
  const submitBtn = document.getElementById("submit-btn");
  const resetBtn = document.getElementById("reset-btn");
  const loadingBox = document.getElementById("loading-indicator");
  const errorBanner = document.getElementById("error-banner");
  const errorMessage = document.getElementById("error-message");
  const resultPanel = document.getElementById("result-panel");
  const resultHeading = document.getElementById("result-disease-heading");
  const resultCauses = document.getElementById("result-causes");
  const resultPrecautions = document.getElementById("result-precautions");
  const resultMedicines = document.getElementById("result-medicines");
  const matchedSymptomsList = document.getElementById("matched-symptoms-list");
  const guideLink = document.getElementById("guide-link");

  if (!form || !input) {
    return;
  }

  let supportedSymptoms = [];
  let supportedCombinations = [];
  const selectedChips = [];

  const initialDataEl = document.getElementById("initial-symptoms-data");
  if (initialDataEl) {
    try {
      const parsed = JSON.parse(initialDataEl.textContent || "{}");
      supportedSymptoms = Array.isArray(parsed.symptoms) ? parsed.symptoms : [];
      supportedCombinations = Array.isArray(parsed.combinations) ? parsed.combinations : [];
    } catch (_err) {
      // Fallback to /api/symptoms below
    }
  }

  async function refreshSupportedSymptoms() {
    try {
      const res = await fetch("/api/symptoms");
      if (!res.ok) return;
      const data = await res.json();
      if (Array.isArray(data.symptoms)) supportedSymptoms = data.symptoms;
      if (Array.isArray(data.combinations)) supportedCombinations = data.combinations;
    } catch (_err) {
      // Initial embedded data remains usable
    }
  }

  function showError(msg) {
    errorMessage.textContent = msg;
    errorBanner.hidden = false;
    input.setAttribute("aria-invalid", "true");
  }

  function clearError() {
    errorBanner.hidden = true;
    errorMessage.textContent = "";
    input.removeAttribute("aria-invalid");
  }

  function hideResult() {
    resultPanel.hidden = true;
  }

  function setLoading(isLoading) {
    loadingBox.hidden = !isLoading;
    submitBtn.disabled = isLoading;
    submitBtn.textContent = isLoading ? "Analyzing..." : "Analyze Symptoms";
  }

  function renderChips() {
    chipsContainer.innerHTML = "";
    if (chipsHeader) {
      chipsHeader.hidden = selectedChips.length === 0;
    }

    selectedChips.forEach((symptom) => {
      const chip = document.createElement("span");
      chip.className = "chip";

      const label = document.createElement("span");
      label.textContent = symptom;

      const removeBtn = document.createElement("button");
      removeBtn.type = "button";
      removeBtn.className = "chip-remove";
      removeBtn.setAttribute("aria-label", `Remove ${symptom}`);
      removeBtn.textContent = "×";
      removeBtn.addEventListener("click", () => {
        const idx = selectedChips.findIndex(
          (item) => item.toLowerCase() === symptom.toLowerCase()
        );
        if (idx !== -1) {
          selectedChips.splice(idx, 1);
          renderChips();
        }
      });

      chip.appendChild(label);
      chip.appendChild(removeBtn);
      chipsContainer.appendChild(chip);
    });
  }

  function addSymptomTerm(rawTerm) {
    const terms = rawTerm
      .split(",")
      .map((t) => t.trim())
      .filter(Boolean);

    let added = false;
    terms.forEach((term) => {
      const exists = selectedChips.some(
        (existing) => existing.toLowerCase() === term.toLowerCase()
      );
      if (!exists) {
        selectedChips.push(term);
        added = true;
      }
    });

    if (added) {
      renderChips();
    }
    return added;
  }

  function clearSelectedChips() {
    selectedChips.length = 0;
    renderChips();
  }

  function hideSuggestions() {
    suggestionsList.hidden = true;
    suggestionsList.innerHTML = "";
    input.setAttribute("aria-expanded", "false");
  }

  function showSuggestions(query) {
    const rawParts = query.split(",");
    const currentFragment = rawParts[rawParts.length - 1].trim().toLowerCase();

    if (!currentFragment) {
      hideSuggestions();
      return;
    }

    const matchingSingle = supportedSymptoms.filter(
      (s) =>
        s.toLowerCase().includes(currentFragment) &&
        !selectedChips.some((c) => c.toLowerCase() === s.toLowerCase())
    );

    const matchingCombos = supportedCombinations.filter((c) =>
      c.toLowerCase().includes(currentFragment)
    );

    const combined = [
      ...matchingSingle.slice(0, 6).map((text) => ({ text, kind: "Symptom" })),
      ...matchingCombos.slice(0, 3).map((text) => ({ text, kind: "Dataset Combination" })),
    ];

    if (combined.length === 0) {
      hideSuggestions();
      return;
    }

    suggestionsList.innerHTML = "";
    combined.forEach((item) => {
      const li = document.createElement("li");
      li.setAttribute("role", "option");

      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "suggestion-btn";

      const textSpan = document.createElement("span");
      textSpan.textContent = item.text;

      const kindBadge = document.createElement("span");
      kindBadge.className = "tag";
      kindBadge.textContent = item.kind;

      btn.appendChild(textSpan);
      btn.appendChild(kindBadge);

      btn.addEventListener("click", () => {
        if (item.kind === "Dataset Combination") {
          clearSelectedChips();
        }
        addSymptomTerm(item.text);
        input.value = "";
        clearError();
        hideSuggestions();
        input.focus();
      });

      li.appendChild(btn);
      suggestionsList.appendChild(li);
    });

    suggestionsList.hidden = false;
    input.setAttribute("aria-expanded", "true");
  }

  function collectCombinedSymptoms() {
    const typedTerms = input.value
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);

    const merged = [...selectedChips];
    typedTerms.forEach((term) => {
      if (!merged.some((m) => m.toLowerCase() === term.toLowerCase())) {
        merged.push(term);
      }
    });
    return merged.join(", ");
  }

  function renderResult(data) {
    resultHeading.textContent = data.predicted_disease || "Unknown Condition";
    resultCauses.textContent = data.causes || "Not available in dataset.";
    resultPrecautions.textContent = data.precautions || "Not available in dataset.";
    resultMedicines.textContent = data.medicines || "Not available in dataset.";

    matchedSymptomsList.innerHTML = "";
    const symptomsList = Array.isArray(data.matched_symptoms) ? data.matched_symptoms : [];
    symptomsList.forEach((sym) => {
      const tag = document.createElement("span");
      tag.className = "tag";
      tag.textContent = sym;
      matchedSymptomsList.appendChild(tag);
    });

    if (guideLink && data.predicted_disease) {
      guideLink.href = `/disease-guide?q=${encodeURIComponent(data.predicted_disease)}`;
    }

    resultPanel.hidden = false;
  }

  async function submitPrediction() {
    clearError();
    hideResult();
    hideSuggestions();

    const combined = collectCombinedSymptoms();
    if (!combined) {
      showError("Please enter at least one symptom or select from the supported symptoms list.");
      input.focus();
      return;
    }

    setLoading(true);
    try {
      const response = await fetch("/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ symptoms: combined }),
      });

      let data;
      try {
        data = await response.json();
      } catch (_parseErr) {
        throw new Error("Received an unexpected response format from the server.");
      }

      if (!response.ok || data.error) {
        showError(
          data.error ||
            "No matching disease was found in the dataset for those symptoms."
        );
        return;
      }

      renderResult(data);
    } catch (err) {
      if (err instanceof TypeError) {
        showError("Unable to reach the MediPredict server. Please verify the Flask server is running and try again.");
      } else {
        showError(err.message || "An unexpected error occurred while analyzing symptoms.");
      }
    } finally {
      setLoading(false);
    }
  }

  input.addEventListener("input", () => {
    clearError();
    showSuggestions(input.value);
  });

  input.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && e.isComposing) {
      e.preventDefault();
      return;
    }
    if (e.key === "Escape") {
      hideSuggestions();
    }
  });

  if (addChipBtn) {
    addChipBtn.addEventListener("click", () => {
      const val = input.value.trim();
      if (!val) {
        showError("Type a symptom before clicking Add Symptom.");
        input.focus();
        return;
      }
      addSymptomTerm(val);
      input.value = "";
      clearError();
      hideSuggestions();
      input.focus();
    });
  }

  if (clearChipsBtn) {
    clearChipsBtn.addEventListener("click", () => {
      clearSelectedChips();
      clearError();
      input.focus();
    });
  }

  document.querySelectorAll("[data-add-symptom]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const sym = btn.getAttribute("data-add-symptom") || "";
      if (sym) {
        addSymptomTerm(sym);
        clearError();
      }
    });
  });

  document.querySelectorAll("[data-example]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const example = btn.getAttribute("data-example") || "";
      clearSelectedChips();
      addSymptomTerm(example);
      input.value = "";
      clearError();
      hideSuggestions();
      submitPrediction();
    });
  });

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    submitPrediction();
  });

  resetBtn.addEventListener("click", () => {
    clearSelectedChips();
    input.value = "";
    clearError();
    hideResult();
    hideSuggestions();
    input.focus();
  });

  document.addEventListener("click", (e) => {
    if (!form.contains(e.target)) {
      hideSuggestions();
    }
  });

  // Support deep link from Home or Disease Guide (?symptoms=...)
  const params = new URLSearchParams(window.location.search);
  const prefill = params.get("symptoms");
  if (prefill && prefill.trim()) {
    addSymptomTerm(prefill);
    submitPrediction();
  }

  refreshSupportedSymptoms();
})();
