const adminLoginForm = document.getElementById("admin-login-form");
const loginMessage = document.getElementById("login-message");
const loginButton = document.getElementById("login-button");
const apiBase = window.location.port && window.location.port !== "8000"
    ? `${window.location.protocol}//${window.location.hostname}:8000`
    : "";

function showLoginMessage(message, isError = true) {
    loginMessage.textContent = message;
    loginMessage.className = isError
        ? "text-sm text-rose-700"
        : "text-sm text-emerald-700";
}

async function redirectIfAdminSessionExists() {
    const token = localStorage.getItem("access_token");
    if (!token) return;

    try {
        const response = await fetch(`${apiBase}/admin/stats`, {
            headers: { "Authorization": `Bearer ${token}` }
        });
        if (response.ok) {
            localStorage.setItem("is_admin", "true");
            window.location.href = "./admin.html";
            return;
        }
        if (response.status === 401 || response.status === 403) {
            localStorage.removeItem("access_token");
            localStorage.removeItem("is_admin");
            return;
        }
        showLoginMessage("Could not verify the existing session. Please try again.");
    } catch (error) {
        console.error("Admin session check failed:", error);
        showLoginMessage("Cannot reach the server. Please try again.");
    }
}

adminLoginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    loginButton.disabled = true;
    loginMessage.classList.add("hidden");

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;

    try {
        const response = await fetch(`${apiBase}/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username, password })
        });
        const data = await response.json();

        if (!response.ok) {
            showLoginMessage(data.detail || "Sign in failed. Check your credentials and try again.");
            return;
        }
        if (!data.is_admin) {
            showLoginMessage("This account does not have administrator access.");
            return;
        }

        localStorage.setItem("access_token", data.access_token);
        localStorage.setItem("is_admin", "true");
        window.location.href = "./admin.html";
    } catch (error) {
        console.error("Admin login request failed:", error);
        showLoginMessage("Cannot reach the server. Check that the backend is running.");
    } finally {
        loginButton.disabled = false;
    }
});

redirectIfAdminSessionExists();
