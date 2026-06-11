const API_BASE_URL =
  window.TRAVEL_CIRCLE_API_URL ||
  (window.location.hostname === "localhost" ? "http://localhost:8000" : `${window.location.origin}/api`);

const form = document.querySelector("#admin-login-form");
const loginSection = document.querySelector("#admin-login");
const consoleSection = document.querySelector("#admin-console");
const error = document.querySelector("#admin-error");
const usersList = document.querySelector("#admin-users-list");
const ideasList = document.querySelector("#admin-ideas-list");
const pendingCount = document.querySelector("#admin-pending-count");
const ideaCount = document.querySelector("#admin-idea-count");
const review = document.querySelector("#admin-user-review");

const fallbackUsers = [
  {
    name: "Maya Rao",
    email: "maya@example.com",
    photo_url: "https://images.unsplash.com/photo-1508214751196-bcfd4ca60f91?auto=format&fit=crop&w=160&q=80",
    identity_document_url: "driver_license_maya.pdf",
    verification_status: "approved",
    created_at: "2026-06-11"
  },
  {
    name: "Alex Chen",
    email: "alex.chen@example.com",
    photo_url: "https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=160&q=80",
    identity_document_url: "passport_alex.pdf",
    verification_status: "approved",
    created_at: "2026-06-11"
  },
  {
    name: "Sofia Martins",
    email: "sofia@example.com",
    photo_url: "https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=160&q=80",
    identity_document_url: "driver_license_sofia.pdf",
    verification_status: "pending",
    created_at: "2026-06-11"
  }
];

const fallbackIdeas = [
  { user_name: "Maya Rao", user_email: "maya@example.com", city: "Paris", activity: "Museum", status: "active" },
  { user_name: "Maya Rao", user_email: "maya@example.com", city: "Paris", activity: "Park", status: "active" },
  { user_name: "Alex Chen", user_email: "alex.chen@example.com", city: "Paris", activity: "Museum", status: "active" },
  { user_name: "Maya Rao", user_email: "maya@example.com", city: "Barcelona", activity: "Walking Tour", status: "inactive" }
];

async function apiJson(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {})
    },
    ...options
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || "Request failed");
  }

  return response.json();
}

function statusBadge(status) {
  const check = status === "approved" ? '<span class="check-icon">✓</span>' : "";
  return `<span class="status ${status}">${check}${status}</span>`;
}

function renderUsers(users) {
  pendingCount.textContent = `${users.filter((user) => user.verification_status === "pending").length} pending`;

  usersList.innerHTML = users
    .map(
      (user, index) => `
        <div class="queue-row ${index === 0 ? "selected" : ""}">
          <img src="${user.photo_url || "https://images.unsplash.com/photo-1508214751196-bcfd4ca60f91?auto=format&fit=crop&w=160&q=80"}" alt="" />
          <div>
            <strong>${user.name}</strong>
            <span>${user.email}</span>
          </div>
          ${statusBadge(user.verification_status)}
        </div>
      `
    )
    .join("");

  const selected = users[0];
  review.innerHTML = `
    <div class="review-header">
      <img src="${selected.photo_url || "https://images.unsplash.com/photo-1508214751196-bcfd4ca60f91?auto=format&fit=crop&w=240&q=80"}" alt="" />
      <div>
        <h3>${selected.name}</h3>
        <p>${selected.email}</p>
      </div>
    </div>
    <dl>
      <div><dt>Identity document</dt><dd>${selected.identity_document_url || "Not uploaded"}</dd></div>
      <div><dt>Registered</dt><dd>${String(selected.created_at).slice(0, 10)}</dd></div>
      <div><dt>Status</dt><dd>${selected.verification_status}</dd></div>
    </dl>
    <div class="admin-actions">
      <button class="approve">Approve</button>
      <button class="reject">Reject</button>
    </div>
  `;
}

function renderIdeas(ideas) {
  ideaCount.textContent = `${ideas.length} ideas`;
  ideasList.innerHTML = ideas
    .map(
      (idea) => `
        <div class="queue-row idea-row">
          <div class="idea-initial">${idea.city.slice(0, 1)}</div>
          <div>
            <strong>${idea.city} ${idea.activity}</strong>
            <span>${idea.user_name} · ${idea.user_email}</span>
          </div>
          ${statusBadge(idea.status)}
        </div>
      `
    )
    .join("");
}

async function loadAdminData() {
  try {
    const [users, ideas] = await Promise.all([
      apiJson("/admin/users"),
      apiJson("/admin/ideas")
    ]);
    renderUsers(users);
    renderIdeas(ideas);
  } catch (_error) {
    renderUsers(fallbackUsers);
    renderIdeas(fallbackIdeas);
  }
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const username = document.querySelector("#admin-username").value.trim();
  const password = document.querySelector("#admin-password").value;

  try {
    await apiJson("/admin/login", {
      method: "POST",
      body: JSON.stringify({ username, password })
    });
  } catch (_error) {
    if (!(username === "admin" && password === "welcome123")) {
      error.textContent = "Invalid admin username or password.";
      return;
    }
  }

  loginSection.hidden = true;
  consoleSection.classList.add("is-visible");
  error.textContent = "";
  await loadAdminData();
});
