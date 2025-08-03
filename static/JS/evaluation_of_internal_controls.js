function addInternalControlRows() {
  const tableBody = document.getElementById("evaluationBody");
  for (let i = 0; i < 9; i++) {
    const newRow = document.createElement("tr");
    newRow.innerHTML = `
      <td><input type="text" class="form-control" name="direct[]" placeholder="Direct WP" required></td>
      <td><input type="text" class="form-control" name="indirect[]" placeholder="Indirect WP" required></td>
      <td>
        <select class="form-select" name="Control_Appropriate" required>
          <option value="">Select</option>
          <option value="Yes">Yes</option>
          <option value="No">No</option>
        </select>
      </td>
      <td><textarea name="direct_or_indirect_reason[]" class="form-control" required></textarea></td>
      <td><textarea name="implemented_control[]" class="form-control" required></textarea></td>
      <td><textarea name="workdone_record[]" class="form-control" required></textarea></td>
      <td><textarea name="control_deficiencies[]" class="form-control" required></textarea></td>
      <td><textarea name="audit_approach_conclusion[]" class="form-control" required></textarea></td>
    `;
    tableBody.appendChild(newRow);
  }
  updateDeleteButtonState();
}

function deleteInternalControlRows() {
  const tableBody = document.getElementById("evaluationBody");
  for (let i = 0; i < 9 && tableBody.rows.length > 9; i++) {
    tableBody.deleteRow(-1);
  }
  updateDeleteButtonState();
}

function updateDeleteButtonState() {
  const deleteBtn = document.getElementById("deleteControlBtn");
  const tableBody = document.getElementById("evaluationBody");
  deleteBtn.disabled = tableBody.rows.length <= 9;
}

function populateInternalControlsTable(data) {
  const tableBody = document.getElementById("evaluationBody");
  tableBody.innerHTML = "";

  const direct = data.Audit_Planning_Risk_assessment_per_assertion_Direct || [];
  const indirect = data.Audit_Planning_Risk_assessment_per_assertion_Risk_factors_Indirect || [];
  const controlAppropriate = data.Audit_Planning_Risk_assessment_per_assertion_Control_Appropriate || [];
  const why = data.Audit_Planning_Risk_assessment_per_assertion_Why || [];
  const implemented = data.Audit_Planning_Risk_assessment_per_assertion_Implemented_Control || [];
  const workdone = data.Audit_Planning_Risk_assessment_per_assertion_Record_of_workdone || [];
  const deficiencies = data.Audit_Planning_Risk_assessment_per_assertion_control_deficiencies || [];
  const conclude = data.Audit_Planning_Risk_assessment_per_assertion_Overall_Conclude || [];

  const rowCount = Math.max(
    direct.length,
    indirect.length,
    controlAppropriate.length,
    why.length,
    implemented.length,
    workdone.length,
    deficiencies.length,
    conclude.length
  );

  for (let i = 0; i < rowCount; i++) {
    const row = document.createElement("tr");
    row.innerHTML = `
      <td><input type="text" class="form-control" name="direct[]" value="${direct[i] || ""}" required></td>
      <td><input type="text" class="form-control" name="indirect[]" value="${indirect[i] || ""}" required></td>
      <td>
        <select class="form-select" name="Control_Appropriate" required>
          <option value="">Select</option>
          <option value="Yes" ${controlAppropriate[i] === "Yes" ? "selected" : ""}>Yes</option>
          <option value="No" ${controlAppropriate[i] === "No" ? "selected" : ""}>No</option>
        </select>
      </td>
      <td><textarea name="direct_or_indirect_reason[]" class="form-control" required>${why[i] || ""}</textarea></td>
      <td><textarea name="implemented_control[]" class="form-control" required>${implemented[i] || ""}</textarea></td>
      <td><textarea name="workdone_record[]" class="form-control" required>${workdone[i] || ""}</textarea></td>
      <td><textarea name="control_deficiencies[]" class="form-control" required>${deficiencies[i] || ""}</textarea></td>
      <td><textarea name="audit_approach_conclusion[]" class="form-control" required>${
        conclude[i] || ""
      }</textarea></td>
    `;
    tableBody.appendChild(row);
  }

  updateDeleteButtonState();
}

window.onload = function () {
  updateDeleteButtonState();

  try {
    if (
      typeof existingInternalControlData !== "undefined" &&
      Object.keys(existingInternalControlData).length > 0 &&
      existingInternalControlData["Audit_Planning_Risk_assessment_per_assertion_Direct"]?.length > 0
    ) {
      populateInternalControlsTable(existingInternalControlData);
    } else {
      addInternalControlRows(); // Show default 9 rows if no data
    }
  } catch (err) {
    console.error("Failed to load table:", err);
    addInternalControlRows(); // fallback
  }
};




