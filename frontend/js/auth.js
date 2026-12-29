function checkAuth() {
    const token = localStorage.getItem("access_token");

    if (!token) {
        window.location.replace("/pages/login.html");
    }
}

function logout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("is_admin");
    window.location.replace("/index.html");
}

function syncAuthNavigation() {
    const isAuthenticated = Boolean(localStorage.getItem("access_token"));

    document.querySelectorAll("[data-auth-logout]").forEach((element) => {
        element.hidden = !isAuthenticated;
    });
    document.querySelectorAll("[data-auth-guest]").forEach((element) => {
        element.hidden = isAuthenticated;
    });
    document.querySelectorAll("[data-authenticated-only]").forEach((element) => {
        element.hidden = !isAuthenticated;
    });
}

syncAuthNavigation();

window.addEventListener("storage", (event) => {
    if (event.key !== "access_token") return;

    syncAuthNavigation();
    if (!event.newValue) {
        window.location.replace("/index.html");
    }
});
