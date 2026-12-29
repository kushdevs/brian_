document.querySelector("form").addEventListener("submit", async (event) => {
    event.preventDefault();

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;

    try {
        const apiBase = window.location.port && window.location.port !== "8000"
            ? `${window.location.protocol}//${window.location.hostname}:8000`
            : "";
        const response = await fetch(`${apiBase}/login`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ username, password })
        });
        const data = await response.json();

        if (!response.ok) {
            alert(data.detail || "Login failed. Please try again.");
            return;
        }

        localStorage.setItem("access_token", data.access_token);
        localStorage.setItem("is_admin", data.is_admin ? "true" : "false");
        window.location.href = data.is_admin ? "admin.html" : "chat.html";
    } catch (error) {
        console.error("Login request failed:", error);
        alert("Cannot reach the server. Please try again later.");
    }
});

if (localStorage.getItem("access_token")) {
    window.location.href = localStorage.getItem("is_admin") === "true"
        ? "admin.html"
        : "chat.html";
}
