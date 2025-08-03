function toggleCommentBox(value) {
  const commentBox = document.getElementById("verdictComment");
  if (value === "disapprove") {
    commentBox.disabled = false;
  } else {
    commentBox.disabled = true;
  }
}

// Initialize on page load (ensure it's in sync)
document.addEventListener("DOMContentLoaded", function () {
  toggleCommentBox(document.getElementById("actionSelect").value);
});
