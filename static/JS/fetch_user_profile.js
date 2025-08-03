const searchInput = document.getElementById("teamSearchInput");
const listContainer = document.getElementById("teamMemberList");
const selectedMembersContainer = document.getElementById("selectedMembers");
const auditManagersHiddenInput = document.getElementById("auditManagersString");

const selectedEmails = new Set(); // Track selected audit manager emails

function updateHiddenInput() {
  auditManagersHiddenInput.value = Array.from(selectedEmails).join(" || ");
}

function selectMember(name, email, profile_picture) {
  if (selectedEmails.has(email)) return;

  selectedEmails.add(email);
  updateHiddenInput();

  const span = document.createElement("span");
  span.className = "badge bg-light text-dark rounded-pill me-2 d-inline-flex align-items-center mb-1";
  span.innerHTML = `
    <img src="${profile_picture || "/static/IMAGES/default_profile.jpg"}" class="rounded-circle me-1" width="20" height="20" />
    <strong>${name}</strong>
    <button type="button" class="btn-close btn-close-sm ms-2" aria-label="Remove"></button>
  `;

  span.querySelector(".btn-close").addEventListener("click", () => {
    selectedEmails.delete(email);
    updateHiddenInput();
    span.remove();
  });

  selectedMembersContainer.appendChild(span);
  searchInput.value = "";
  listContainer.style.display = "none";
}

searchInput.addEventListener("input", () => {
  const query = searchInput.value.trim();

  if (!query) {
    listContainer.innerHTML = "";
    listContainer.style.display = "none";
    return;
  }

  fetch(`/search_members?q=${encodeURIComponent(query)}`)
    .then((response) => response.json())
    .then((data) => {
      listContainer.innerHTML = "";

      if (data.length === 0) {
        listContainer.style.display = "none";
        return;
      }

      data.forEach((member) => {
        const li = document.createElement("li");
        li.className = "list-group-item d-flex justify-content-between align-items-center team-member";
        li.innerHTML = `
          <div class="d-flex align-items-center">
            <img src="${member.profile_picture || "/static/IMAGES/default_profile.jpg"}" class="rounded-circle me-2" width="32" height="32">
            <div>
              <strong>${member.full_name}</strong><br>
              <small class="text-muted">${member.email}</small>
            </div>
          </div>
          <button type="button" class="btn btn-sm text-muted">
            <i class="fas fa-plus"></i>
          </button>
        `;
        li.querySelector("button").addEventListener("click", () => {
          selectMember(member.full_name, member.email, member.profile_picture);
        });

        listContainer.appendChild(li);
      });

      listContainer.style.display = "block";
    })
    .catch((error) => {
      console.error("Search failed:", error);
      listContainer.innerHTML = "";
      listContainer.style.display = "none";
    });
});

window.addEventListener("DOMContentLoaded", () => {
  listContainer.style.display = "none";

  // 🟩 Prepopulate already selected audit managers (if any)
  const preselectedEmails = window.preselectedAuditManagers || [];
  preselectedEmails.forEach(email => {
    selectMember(email, email, null);  // fallback: email used as name
  });
});
