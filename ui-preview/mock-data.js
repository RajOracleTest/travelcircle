const API_BASE_URL =
  window.TRAVEL_CIRCLE_API_URL ||
  (window.location.hostname === "localhost" ? "http://localhost:8000" : `${window.location.origin}/api`);

const fallbackTraveler = {
  id: 2,
  email: "maya@example.com",
  password: "travel123",
  name: "Maya Rao",
  ideas: [
    {
      city: "Paris",
      activity: "Museum",
      start_time: "Jun 20, 2:00 PM",
      duration_minutes: 180,
      status: "active"
    },
    {
      city: "Paris",
      activity: "Park",
      start_time: "Jun 21, 10:00 AM",
      duration_minutes: 120,
      status: "active"
    }
  ],
  matches: [
    {
      matched_email: "alex.chen@example.com",
      city: "Paris",
      activity: "Museum"
    }
  ]
};

let activeTraveler = fallbackTraveler;

const ideaContainer = document.querySelector("#mock-ideas");
const matchContainer = document.querySelector("#mock-matches");
const ideaCount = document.querySelector("#mock-idea-count");
const matchCount = document.querySelector("#mock-match-count");
const userSummary = document.querySelector("#mock-user-summary");
const loginForm = document.querySelector("#traveler-login-form");
const loginError = document.querySelector("#traveler-login-error");

function formatDuration(minutes) {
  const hours = Math.floor(minutes / 60);
  const remainder = minutes % 60;
  if (hours && remainder) return `${hours} hr ${remainder} min`;
  if (hours) return `${hours} hr`;
  return `${minutes} min`;
}

function renderTravelerData(traveler, ideas, matches) {
  if (!ideaContainer || !matchContainer) return;

  ideaCount.textContent = ideas.length;
  matchCount.textContent = matches.length;
  userSummary.textContent = `${traveler.name} · ${traveler.email}`;

  ideaContainer.innerHTML = ideas
    .map(
      (idea) => `
        <article class="idea-card">
          <div>
            <h3>${idea.city} ${idea.activity}</h3>
            <p>${idea.start_time} · ${formatDuration(idea.duration_minutes)}</p>
          </div>
          <span class="pill">${idea.status === "inactive" ? "Inactive" : "Private"}</span>
        </article>
      `
    )
    .join("");

  matchContainer.innerHTML = matches
    .map(
      (match) => `
        <article class="match-card">
          <p class="eyebrow">Matched traveler</p>
          <h3>${match.matched_email}</h3>
          <p>Same city, same activity, and overlapping time window.</p>
        </article>
      `
    )
    .join("");
}

async function apiJson(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(options.headers || {})
    },
    ...options
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || "Request failed");
  }

  return response.json();
}

async function loadTravelerDashboard(traveler) {
  activeTraveler = traveler;

  try {
    const [ideas, matches] = await Promise.all([
      apiJson(`/users/${traveler.id}/ideas`),
      apiJson(`/users/${traveler.id}/matches`)
    ]);
    renderTravelerData(traveler, ideas, matches);
  } catch (_error) {
    renderTravelerData(fallbackTraveler, fallbackTraveler.ideas, fallbackTraveler.matches);
  }
}

loginForm?.addEventListener("submit", async (event) => {
  event.preventDefault();

  const email = document.querySelector("#traveler-email").value.trim();
  const password = document.querySelector("#traveler-password").value;

  try {
    const traveler = await apiJson("/auth/login", {
      method: "POST",
      body: JSON.stringify({ email, password })
    });
    loginError.textContent = "";
    await loadTravelerDashboard(traveler);
    window.location.hash = "dashboard";
    return;
  } catch (_error) {
    if (email === fallbackTraveler.email && password === fallbackTraveler.password) {
      loginError.textContent = "";
      renderTravelerData(fallbackTraveler, fallbackTraveler.ideas, fallbackTraveler.matches);
      window.location.hash = "dashboard";
      return;
    }
  }

  loginError.textContent = "Invalid test username or password.";
});

renderTravelerData(activeTraveler, activeTraveler.ideas, activeTraveler.matches);
