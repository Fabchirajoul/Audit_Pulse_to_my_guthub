      const sectionCounters = {};

      function addSectionRow(section) {
        const container = document.getElementById(`section${section}`);
        const row = document.createElement("div");
        row.className = "row g-2 align-items-end mb-2";
        row.setAttribute("data-section", section);
        row.innerHTML = getSectionFields(section);
        container.insertBefore(row, container.querySelector(".control-buttons"));
        sectionCounters[section] = (sectionCounters[section] || 0) + 1;
        updateDeleteButton(section);
      }

      function deleteSectionRow(section) {
        const container = document.getElementById(`section${section}`);
        const rows = container.querySelectorAll(`.row[data-section="${section}"]`);
        if (rows.length > 1) {
          container.removeChild(rows[rows.length - 1]);
          sectionCounters[section]--;
          updateDeleteButton(section);
        }
      }

      function updateDeleteButton(section) {
        const btn = document.getElementById(`deleteBtn${section}`);
        btn.disabled = sectionCounters[section] <= 1;
      }

      function getSectionFields(section) {
        switch (section) {
          case "A":
            return `
          <div class="col-md-4"><input class="form-control" placeholder="Document Name"></div>
          <div class="col-md-4"><input class="form-control" placeholder="Comments"></div>
          <div class="col-md-4"><input class="form-control" placeholder="Risk Identified"></div>
        `;
          case "B":
            return `
          <div class="col-md-4"><input class="form-control" placeholder="Committee"></div>
          <div class="col-md-4"><input type="date" class="form-control"></div>
          <div class="col-md-4"><input class="form-control" placeholder="Risk Identified"></div>
        `;
          case "C":
            return `
          <div class="col-md-4"><input class="form-control" placeholder="Report Name"></div>
          <div class="col-md-4"><input type="date" class="form-control"></div>
          <div class="col-md-4"><input class="form-control" placeholder="Risk Identified"></div>
        `;
          case "D":
            return `
          <div class="col-md-2"><input class="form-control" placeholder="Name"></div>
          <div class="col-md-2"><input class="form-control" placeholder="Position"></div>
          <div class="col-md-2"><input class="form-control" placeholder="Interview Notes"></div>
          <div class="col-md-2"><input class="form-control" placeholder="Interest (Y/N)"></div>
          <div class="col-md-2"><input class="form-control" placeholder="Interest Details"></div>
          <div class="col-md-2"><input class="form-control" placeholder="Fraud Info"></div>
        `;
          case "E":
            return `
          <div class="col-md-6"><input class="form-control" placeholder="Platform"></div>
          <div class="col-md-6"><input class="form-control" placeholder="Article Summary"></div>
        `;
          case "F":
            return `
          <div class="col-md-6"><input class="form-control" placeholder="Policy Name"></div>
          <div class="col-md-6"><input class="form-control" placeholder="Comments"></div>
        `;
          default:
            return "";
        }
      }

      function renderControlButtons(section) {
        const container = document.getElementById(`section${section}`);
        const controlRow = document.createElement("div");
        controlRow.className = "row control-buttons mb-2";
        controlRow.innerHTML = `
      <div class="col text-end">
        <button type="button" class="btn btn-sm btn-success me-2" onclick="addSectionRow('${section}')">Add</button>
        <button type="button" class="btn btn-sm btn-danger" id="deleteBtn${section}" onclick="deleteSectionRow('${section}')">Delete</button>
      </div>
    `;
        container.appendChild(controlRow);
      }

      document.addEventListener("DOMContentLoaded", () => {
        ["A", "B", "C", "D", "E", "F"].forEach((section) => {
          renderControlButtons(section);
          addSectionRow(section); // Add one initial row
        });
      });