document.addEventListener("DOMContentLoaded", function () {
    const body = document.body;
    const sidebar = document.getElementById("sidebar");
    const overlay = document.getElementById("sidebarOverlay");
    const toggle = document.getElementById("sidebarToggle");
    const close = document.getElementById("sidebarClose");
    const themeToggle = document.getElementById("themeToggle");
    const themeIcon = document.getElementById("themeIcon");
    const profileMenu = document.querySelector(".profile-dropdown");

    /* ---------- Sidebar (mobile) ---------- */

    function openSidebar() {
        if (sidebar) sidebar.classList.add("show");
        if (overlay) overlay.classList.add("show");
        body.classList.add("sidebar-open");
    }

    function closeSidebar() {
        if (sidebar) sidebar.classList.remove("show");
        if (overlay) overlay.classList.remove("show");
        body.classList.remove("sidebar-open");
    }

    if (toggle) toggle.addEventListener("click", openSidebar);
    if (close) close.addEventListener("click", closeSidebar);
    if (overlay) overlay.addEventListener("click", closeSidebar);

    document.querySelectorAll(".sidebar-link").forEach(function (link) {
        link.addEventListener("click", function () {
            if (window.innerWidth < 992) closeSidebar();
        });
    });

    window.addEventListener("resize", function () {
        if (window.innerWidth >= 992) closeSidebar();
    });

    /* ---------- Profile menu ---------- */

    function closeProfileMenu() {
        if (profileMenu) profileMenu.removeAttribute("open");
    }

    document.addEventListener("click", function (event) {
        if (profileMenu && !profileMenu.contains(event.target)) closeProfileMenu();
    });

    document.addEventListener("keydown", function (event) {
        if (event.key === "Escape") {
            closeSidebar();
            closeProfileMenu();
        }
    });

    /* ---------- Light / dark theme ---------- */

    function updateThemeIcon() {
        if (!themeIcon) return;

        const theme = document.documentElement.getAttribute("data-bs-theme");
        themeIcon.className = theme === "dark"
            ? "bi bi-sun"
            : "bi bi-moon-stars";
    }

    updateThemeIcon();

    if (themeToggle) {
        themeToggle.addEventListener("click", function () {
            const currentTheme = document.documentElement.getAttribute("data-bs-theme");
            const newTheme = currentTheme === "dark" ? "light" : "dark";

            document.documentElement.setAttribute("data-bs-theme", newTheme);
            localStorage.setItem("ims-theme", newTheme);
            updateThemeIcon();
        });
    }

    /* ---------- Messages ---------- */
    /* Success and info messages disappear after 5 seconds.
       Errors and warnings stay until the user closes them. */

    document
        .querySelectorAll(".messages-container .alert-success, .messages-container .alert-info")
        .forEach(function (alertBox) {
            setTimeout(function () {
                if (!document.body.contains(alertBox)) return;

                if (window.bootstrap && window.bootstrap.Alert) {
                    window.bootstrap.Alert.getOrCreateInstance(alertBox).close();
                } else {
                    alertBox.remove();
                }
            }, 5000);
        });
});