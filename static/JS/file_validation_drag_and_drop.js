document.addEventListener('DOMContentLoaded', function () {
  const fileInput = document.getElementById('fileInput');
  const dropZone = document.getElementById('uploadDropZone');
  const fileNameField = document.getElementById('selectedFileName');

  const allowedTypes = [
    'application/pdf',
    'application/vnd.ms-excel',
    'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
    'text/csv'
  ];

  // Handle file input change
  fileInput.addEventListener('change', function () {
    const file = this.files[0];
    if (file && allowedTypes.includes(file.type)) {
      fileNameField.value = file.name;
    } else {
      fileNameField.value = '';
      alert('Invalid file type. Only PDF, Excel, or CSV files are allowed.');
      this.value = '';
    }
  });

  // Prevent default behaviors
  ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(eventName => {
    dropZone.addEventListener(eventName, e => e.preventDefault(), false);
    document.body.addEventListener(eventName, e => e.preventDefault(), false);
  });

  // Highlight on drag
  dropZone.addEventListener('dragover', () => dropZone.classList.add('border-info'), false);
  dropZone.addEventListener('dragleave', () => dropZone.classList.remove('border-info'), false);

  // Handle drop
  dropZone.addEventListener('drop', function (e) {
    dropZone.classList.remove('border-info');
    const droppedFile = e.dataTransfer.files[0];
    if (droppedFile && allowedTypes.includes(droppedFile.type)) {
      fileInput.files = e.dataTransfer.files;
      fileNameField.value = droppedFile.name;
    } else {
      fileNameField.value = '';
      alert('Invalid file type. Only PDF, Excel, or CSV files are allowed.');
    }
  });
});
