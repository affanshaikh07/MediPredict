/**
 * MediPredict Disease Guide interactive catalog, search, symptom filter,
 * and native accessible <dialog> detail modal.
 */
(function () {
  "use strict";

  const filterForm = document.getElementById("guide-filter-form");
  const searchInput = document.getElementById("disease-search");
  const symptomSelect = document.getElementById("symptom-filter");
  const clearBtn = document.getElementById("clear-filters-btn");
  const emptyResetBtn = document.getElementById("empty-reset-btn");
  const statusEl = document.getElementById("guide-status");
  const errorBanner = document.getElementById("guide-error-banner");
  const errorMessage = document.getElementById("guide-error-message");
  const grid = document.getElementById("disease-grid");
  const emptyState = document.getElementById("guide-empty-state");

  const dialog = document.getElementById("disease-detail-dialog");
  const dialogBadge = document.getElementById("dialog-record-badge");
  const dialogTitle = document.getElementById("dialog-disease-title");
  const dialogSymptoms = document.getElementById("dialog-symptoms");
  const dialogCauses = document.getElementById("dialog-causes");
  const dialogPrecautions = document.getElementById("dialog-precautions");
  const dialogMedicines = document.getElementById("dialog-medicines");
  const dialogCheckLink = document.getElementById("dialog-check-link");

  if (!grid || !searchInput || !symptomSelect) {
    return;
  }

  // Light-dismiss fallback for browsers without <dialog closedby="any">
  if (dialog && !("closedBy" in HTMLDialogElement.prototype)) {
    const isOutside = (e, dlg) => {
      const rect = dlg.getBoundingClientRect();
      return (
        e.clientX < rect.left ||
        e.clientX > rect.right ||
        e.clientY < rect.top ||
        e.clientY > rect.bottom
      );
    };
    let pressedOutside = false;
    dialog.addEventListener("pointerdown", (e) => {
      pressedOutside = isOutside(e, dialog);
    });
    dialog.addEventListener("pointerup", (e) => {
      if (pressedOutside && isOutside(e, dialog)) {
        dialog.close();
      }
    });
  }

  function openDetailDialog(entry) {
    if (!dialog) return;

    dialogBadge.textContent = `${entry.record_count} Dataset Records`;
    dialogTitle.textContent = entry.disease;
    dialogCauses.textContent = entry.causes;
    dialogPrecautions.textContent = entry.precautions;
    dialogMedicines.textContent = entry.medicines;

    dialogSymptoms.innerHTML = "";
    (entry.symptoms || []).forEach((sym) => {
      const tag = document.createElement("span");
      tag.className = "tag";
      tag.textContent = sym;
      dialogSymptoms.appendChild(tag);
    });

    if (dialogCheckLink) {
      dialogCheckLink.href = `/symptom-checker?symptoms=${encodeURIComponent(
        entry.symptoms_text || ""
      )}`;
    }

    dialog.showModal();
  }

  function renderCards(diseases) {
    grid.innerHTML = "";

    if (!diseases.length) {
      emptyState.hidden = false;
      statusEl.textContent = "Showing 0 matching conditions.";
      return;
    }

    emptyState.hidden = true;
    statusEl.textContent = `Showing ${diseases.length} condition${diseases.length === 1 ? "" : "s"} from dataset.`;

    diseases.forEach((entry) => {
      const card = document.createElement("article");
      card.className = "card card-interactive";

      const top = document.createElement("div");

      const headerRow = document.createElement("div");
      headerRow.style.display = "flex";
      headerRow.style.justifyContent = "space-between";
      headerRow.style.alignItems = "center";
      headerRow.style.gap = "0.5rem";

      const title = document.createElement("h2");
      title.style.fontSize = "1.25rem";
      title.textContent = entry.disease;

      const countBadge = document.createElement("span");
      countBadge.className = "badge badge-navy";
      countBadge.textContent = `${entry.record_count} rows`;

      headerRow.appendChild(title);
      headerRow.appendChild(countBadge);

      const symptomsRow = document.createElement("div");
      symptomsRow.className = "disease-card-meta";
      symptomsRow.style.marginBlockStart = "0.75rem";
      (entry.symptoms || []).forEach((sym) => {
        const tag = document.createElement("span");
        tag.className = "tag";
        tag.textContent = sym;
        symptomsRow.appendChild(tag);
      });

      const causesP = document.createElement("p");
      causesP.style.marginBlockStart = "0.875rem";
      causesP.style.fontSize = "0.9375rem";
      const causesLabel = document.createElement("strong");
      causesLabel.textContent = "Causes: ";
      causesP.appendChild(causesLabel);
      causesP.appendChild(document.createTextNode(entry.causes));

      const precautionsP = document.createElement("p");
      precautionsP.style.marginBlockStart = "0.4rem";
      precautionsP.style.fontSize = "0.9375rem";
      const precLabel = document.createElement("strong");
      precLabel.textContent = "Precautions: ";
      precautionsP.appendChild(precLabel);
      precautionsP.appendChild(document.createTextNode(entry.precautions));

      top.appendChild(headerRow);
      top.appendChild(symptomsRow);
      top.appendChild(causesP);
      top.appendChild(precautionsP);

      const actions = document.createElement("div");
      actions.style.display = "flex";
      actions.style.gap = "0.5rem";
      actions.style.flexWrap = "wrap";

      const detailBtn = document.createElement("button");
      detailBtn.type = "button";
      detailBtn.className = "btn btn-primary btn-sm";
      detailBtn.textContent = "View Details";
      detailBtn.setAttribute("aria-label", `View full details for ${entry.disease}`);
      detailBtn.addEventListener("click", () => openDetailDialog(entry));

      actions.appendChild(detailBtn);
      card.appendChild(top);
      card.appendChild(actions);
      grid.appendChild(card);
    });
  }

  let debounceTimer = null;

  async function fetchAndRender() {
    errorBanner.hidden = true;
    const params = new URLSearchParams();
    if (searchInput.value.trim()) params.set("q", searchInput.value.trim());
    if (symptomSelect.value.trim()) params.set("symptom", symptomSelect.value.trim());

    try {
      const res = await fetch(`/api/diseases?${params.toString()}`);
      if (!res.ok) {
        throw new Error("Server returned an error while loading diseases.");
      }
      const data = await res.json();
      renderCards(Array.isArray(data.diseases) ? data.diseases : []);
    } catch (err) {
      grid.innerHTML = "";
      emptyState.hidden = true;
      errorMessage.textContent =
        err.message || "Unable to connect to the MediPredict backend.";
      errorBanner.hidden = false;
      statusEl.textContent = "Failed to load disease catalog.";
    }
  }

  function resetFilters() {
    searchInput.value = "";
    symptomSelect.value = "";
    fetchAndRender();
  }

  if (filterForm) {
    filterForm.addEventListener("submit", (e) => {
      e.preventDefault();
      fetchAndRender();
    });
  }

  searchInput.addEventListener("input", () => {
    clearTimeout(debounceTimer);
    debounceTimer = setTimeout(fetchAndRender, 180);
  });

  symptomSelect.addEventListener("change", fetchAndRender);

  if (clearBtn) clearBtn.addEventListener("click", resetFilters);
  if (emptyResetBtn) emptyResetBtn.addEventListener("click", resetFilters);

  // Bind initial SSR cards immediately, then keep live filtering synced via /api/diseases
  const initialDataEl = document.getElementById("initial-diseases-data");
  let initialDiseases = [];
  if (initialDataEl) {
    try {
      initialDiseases = JSON.parse(initialDataEl.textContent || "[]");
    } catch (_err) {
      initialDiseases = [];
    }
  }

  // Support ?q= query parameter from Symptom Checker link
  const initialParams = new URLSearchParams(window.location.search);
  const initialQ = initialParams.get("q");
  if (initialQ) {
    searchInput.value = initialQ;
    fetchAndRender();
  } else if (initialDiseases.length) {
    renderCards(initialDiseases);
  } else {
    fetchAndRender();
  }
})();
