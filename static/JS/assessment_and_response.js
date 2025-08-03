const defaultRows = 9;

function getAssessmentFromCombined(value) {
  if (value >= 7) return "Significant";
  if (value >= 3) return "Standard";
  return "Minimal";
}

function getRequiredFromAssessment(assessment) {
  return { Minimal: "1", Standard: "2", Significant: "3" }[assessment] || "";
}

function createSelect(options, name, className = "", extra = "", selectedValue = "") {
  const opts = options
    .map((opt) => `<option value="${opt}" ${opt === selectedValue ? "selected" : ""}>${opt}</option>`)
    .join("");
  return `<select class="form-select ${className}" name="${name}" ${extra}>
    <option value="" disabled ${selectedValue ? "" : "selected"}>Select</option>${opts}
  </select>`;
}

function createInput(type, name, placeholder, readOnly = false, className = "", defaultValue = "") {
  return `<input type="${type}" class="form-control ${className}" name="${name}" placeholder="${placeholder}" value="${defaultValue}" ${
    readOnly ? "readonly" : ""
  }>`;
}

function createTextarea(name, placeholder, defaultValue = "") {
  return `<textarea class="form-control" name="${name}" placeholder="${placeholder}">${defaultValue}</textarea>`;
}

function createRiskRow(index, data = {}) {
  const riskFactorValue =
    data["Risk factors identified"] ||
    data["Risk_factors_identified"] ||
    data["Risk Identified"] ||
    data["risk_factors_identified"] ||
    "";

  const considerationValue = data["Consideration?"] || data["Consideration"] || "";

  const row = document.createElement("tr");
  row.innerHTML = `
    <td>${createSelect(
      [
        "Existence",
        "Occurrence",
        "Completeness",
        "Accuracy",
        "Valuation",
        "Cut-off",
        "Rights",
        "Classification",
        "Presentation",
      ],
      "Assertion",
      "",
      "",
      data["Assertion"] || ""
    )}</td>

    <td>${createTextarea("Risk factors identified", "Risk Identified", riskFactorValue)}</td>

    <td>${createSelect(["Yes", "No"], "Consideration?", "", "", considerationValue)}</td>

    <td>${createTextarea("Reason", "Reason", data["Reason"] || "")}</td>

    <td>${createSelect(
      ["1", "2", "3"],
      "Magnitude",
      "",
      `onchange="recalculate(${index})"`,
      data["Magnitude"] || ""
    )}</td>

    <td>${createSelect(
      ["1", "2", "3"],
      "Likelihood",
      "",
      `onchange="recalculate(${index})"`,
      data["Likelihood"] || ""
    )}</td>

    <td>${createInput("text", "Combined", "Auto-filled", true, "", data["Combined"] || "")}</td>

    <td>${createInput("text", "Assessment", "Auto-filled", true, "", data["Overall assessment"] || "")}</td>

    <td>${createTextarea("Assessment Reasons", "Assessment Reasons", data["Reasons"] || "")}</td>
  `;
  return row;
}

function createDetailRow(data = {}) {
  const row = document.createElement("tr");
  row.innerHTML = `
     <td>${createInput("text", "Required", "Auto-filled", true, "", data["Required"] || "")}</td>
    <td>${createTextarea("ToC", "ToC", data["ToC"] || "")}</td>
    <td>${createTextarea("SAP", "SAP", data["SAP"] || "")}</td>
    <td>${createTextarea("SToD", "SToD", data["SToD"] || "")}</td>
    <td>${createTextarea("Unknown", "Unknown", data["Unknown"] || "")}</td>
    <td>${createInput("text", "Timing", "Timing", false, "", data["Timing"] || "")}</td>
    <td>${createInput("text", "ToC_Link", "ToC Link", false, "", data["ToC_Link"] || "")}</td>
    <td>${createInput("text", "SAP_Link", "SAP Link", false, "", data["SAP_Link"] || "")}</td>
    <td>${createInput("text", "SToD_Link", "SToD Link", false, "", data["SToD_Link"] || "")}</td>
  `;
  return row;
}

function createRevisedRow(index, data = {}) {
  const row = document.createElement("tr");
  row.innerHTML = `
    <td>${createTextarea("Reason for revision", "Reason", data["Reason for revision"] || "")}</td>
 <td>${createInput("text", "Require Audit", "Auto-filled", true, "", data["Require Audit"] || "")}</td>
    <td>${createTextarea("Why", "Why", data["Why"] || "")}</td>
    <td>${createSelect(
      ["1", "2", "3"],
      "Magnitude",
      "",
      `onchange="recalculateRevised(${index})"`,
      data["Magnitude"] || ""
    )}</td>
    <td>${createSelect(
      ["1", "2", "3"],
      "Likelihood",
      "",
      `onchange="recalculateRevised(${index})"`,
      data["Likelihood"] || ""
    )}</td>
    <td>${createInput("text", "Combined", "Auto-filled", true, "", data["Combined"] || "")}</td>
    <td>${createInput("text", "Assessment", "Auto-filled", true, "", data["Overall assessment"] || "")}</td>
    <td>${createSelect(["1", "2", "3"], "Required", "", "", data["Required"] || "")}</td>
    <td>${createTextarea("TOC", "TOC", data["TOC"] || "")}</td>
    <td>${createTextarea("SAP", "SAP", data["SAP"] || "")}</td>
    <td>${createTextarea("SToD", "SToD", data["SToD"] || "")}</td>
    <td>${createInput("text", "Timing", "Timing", false, "", data["Timing"] || "")}</td>
    <td>${createInput("text", "TOC_Link", "TOC Link", false, "", data["TOC_Link"] || "")}</td>
    <td>${createInput("text", "SAP_Link", "SAP Link", false, "", data["SAP_Link"] || "")}</td>
    <td>${createInput("text", "SToD_Link", "SToD Link", false, "", data["SToD_Link"] || "")}</td>
  `;
  return row;
}

function recalculate(index) {
  const riskRow = document.getElementById("riskAssessmentBody").children[index];
  const detailRow = document.getElementById("detailedAuditBody").children[index];
  const revisedRow = document.getElementById("revisedBody").children[index];

  const mag = riskRow.querySelector('[name="Magnitude"]')?.value;
  const lik = riskRow.querySelector('[name="Likelihood"]')?.value;

  if (mag && lik) {
    const combined = parseInt(mag) * parseInt(lik);
    const assessment = getAssessmentFromCombined(combined);
    riskRow.querySelector('[name="Combined"]').value = combined;
    riskRow.querySelector('[name="Assessment"]').value = assessment;

    if (detailRow) {
      const required = detailRow.querySelector('[name="Required"]');
      if (required) required.value = getRequiredFromAssessment(assessment);
    }

    if (revisedRow) {
      const revisedRequired = revisedRow.querySelector('[name="Require Audit"]');
      if (revisedRequired) revisedRequired.value = assessment;
    }
  }
}

function recalculateRevised(index) {
  const row = document.getElementById("revisedBody").children[index];
  const mag = row.querySelector('[name="Magnitude"]')?.value;
  const lik = row.querySelector('[name="Likelihood"]')?.value;

  if (mag && lik) {
    const combined = parseInt(mag) * parseInt(lik);
    const assessment = getAssessmentFromCombined(combined);
    row.querySelector('[name="Combined"]').value = combined;
    row.querySelector('[name="Assessment"]').value = assessment;
  }
}

function addRiskAssessmentRow() {
  const riskTable = document.getElementById("riskAssessmentBody");
  const detailTable = document.getElementById("detailedAuditBody");
  const revisedTable = document.getElementById("revisedBody");

  const index = riskTable.rows.length;
  const riskRow = createRiskRow(index);
  const detailRow = createDetailRow();
  const revisedRow = createRevisedRow(index);

  riskTable.appendChild(riskRow);
  detailTable.appendChild(detailRow);
  revisedTable.appendChild(revisedRow);

  recalculate(index);
  recalculateRevised(index);
  updateDeleteButtonState();
}

function deleteRiskAssessmentRow() {
  const riskTable = document.getElementById("riskAssessmentBody");
  const detailTable = document.getElementById("detailedAuditBody");
  const revisedTable = document.getElementById("revisedBody");

  if (riskTable.rows.length > defaultRows) {
    riskTable.deleteRow(-1);
    detailTable.deleteRow(-1);
    revisedTable.deleteRow(-1);
  }

  updateDeleteButtonState();
}

function updateDeleteButtonState() {
  const riskTable = document.getElementById("riskAssessmentBody");
  const deleteBtn = document.getElementById("deleteRowBtn");
  if (deleteBtn) {
    deleteBtn.disabled = riskTable.rows.length <= defaultRows;
  }
}

window.addEventListener("DOMContentLoaded", () => {
  const riskRows = (typeof existingRiskData !== "undefined" && existingRiskData.risk_rows) || [];
  const detailRows = (typeof existingRiskData !== "undefined" && existingRiskData.detail_rows) || [];
  const revisedRows = (typeof existingRiskData !== "undefined" && existingRiskData.revised_rows) || [];

  const riskTable = document.getElementById("riskAssessmentBody");
  const detailTable = document.getElementById("detailedAuditBody");
  const revisedTable = document.getElementById("revisedBody");

  const rowCount = Math.max(riskRows.length, detailRows.length, revisedRows.length, defaultRows);

  for (let i = 0; i < rowCount; i++) {
    riskTable.appendChild(createRiskRow(i, riskRows[i] || {}));
    detailTable.appendChild(createDetailRow(detailRows[i] || {}));
    revisedTable.appendChild(createRevisedRow(i, revisedRows[i] || {}));
  }

  for (let i = 0; i < rowCount; i++) {
    try {
      recalculate(i);
      recalculateRevised(i);
    } catch (e) {
      console.warn(`⚠️ Row ${i} failed to recalculate:`, e);
    }
  }

  updateDeleteButtonState();
});
