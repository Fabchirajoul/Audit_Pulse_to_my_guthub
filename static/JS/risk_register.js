document.addEventListener('DOMContentLoaded', () => {
  const container = document.getElementById('risk-table-container');
  const addBtn = document.getElementById('addRiskRow');
  const deleteBtn = document.getElementById('deleteRiskRow');

  function updateDeleteState() {
    const entries = container.querySelectorAll('.risk-entry');
    deleteBtn.disabled = entries.length === 1;
  }

  function updateRiskOutcome(entry) {
    const impact = entry.querySelector('select[name="impact[]"]');
    const likelihood = entry.querySelector('select[name="likelihood[]"]');
    const outcome = entry.querySelector('.risk-outcome');

    const impactVal = parseInt(impact.value) || 0;
    const likelihoodVal = parseInt(likelihood.value) || 0;
    outcome.value = impactVal * likelihoodVal;
  }

  // Update outcome when dropdown changes
  container.addEventListener('change', (e) => {
    if (e.target.name === 'impact[]' || e.target.name === 'likelihood[]') {
      const row = e.target.closest('.risk-entry');
      updateRiskOutcome(row);
    }
  });

  // Add row
  addBtn.addEventListener('click', () => {
    const currentRow = container.querySelector('.risk-entry');
    const newRow = currentRow.cloneNode(true);

    newRow.querySelectorAll('input, textarea').forEach(el => el.value = '');
    newRow.querySelectorAll('select').forEach(select => select.selectedIndex = 0);

    container.appendChild(newRow);
    updateRiskOutcome(newRow);
    updateDeleteState();
  });

  // Delete last row
  deleteBtn.addEventListener('click', () => {
    const rows = container.querySelectorAll('.risk-entry');
    if (rows.length > 1) {
      rows[rows.length - 1].remove();
      updateDeleteState();
    }
  });

  // Initial setup
  updateDeleteState();
  container.querySelectorAll('.risk-entry').forEach(updateRiskOutcome);
});