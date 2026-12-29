document.querySelector("form").addEventListener("submit", async (event) => {
    event.preventDefault();

    const username = document.getElementById("username").value.trim();
    const password = document.getElementById("password").value;

    try {
        const response = await fetch("/login", {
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
        window.location.href = "chat.html";
    } catch (error) {
        console.error("Login request failed:", error);
        alert("Cannot reach the server. Please try again later.");
    }
});

if (localStorage.getItem("access_token")) {
    window.location.href = "chat.html";
}
