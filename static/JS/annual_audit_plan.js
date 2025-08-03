  document.addEventListener("DOMContentLoaded", function () {
    const mainYearSelect = document.getElementById('mainYearSelect');
    const introYearText = document.getElementById('introYearText');
    const introYearInput = document.getElementById('financial_year_intro');

    // Set initial value
    introYearText.textContent = mainYearSelect.value;
    introYearInput.value = mainYearSelect.value;

    // Sync on change
    mainYearSelect.addEventListener('change', function () {
      introYearText.textContent = this.value;
      introYearInput.value = this.value;
    });
  });

  function addResourceRow() {
    const tableBody = document.querySelector('#resourcesTable tbody');
    const newRow = document.createElement('tr');
    newRow.innerHTML = `
      <td><input type="text" class="form-control" name="name[]" placeholder="Enter Resource and Capacity Name here"></td>
      <td><input type="text" class="form-control" name="role[]" placeholder="Enter ROle here "></td>
      <td><input type="text" class="form-control" name="experience[]" placeholder="Enter Experience here"></td>
    `;
    tableBody.appendChild(newRow);
    document.getElementById('deleteRowBtn').disabled = tableBody.rows.length <= 1;
  }

  function deleteResourceRow() {
    const tableBody = document.querySelector('#resourcesTable tbody');
    if (tableBody.rows.length > 1) {
      tableBody.deleteRow(-1);
    }
    document.getElementById('deleteRowBtn').disabled = tableBody.rows.length <= 1;
  }