function addRow(tableId) {
  const table = document.getElementById(tableId);
  const firstRow = table.querySelector('tr');
  const newRow = firstRow.cloneNode(true);

  newRow.querySelectorAll('input').forEach(input => input.value = '');
  table.appendChild(newRow);
}

function deleteRow(tableId) {
  const table = document.getElementById(tableId);
  const rows = table.querySelectorAll('tr');
  if (rows.length > 1) {
    table.removeChild(rows[rows.length - 1]);
  }
}