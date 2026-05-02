document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.getElementById("adminSidebar");
    const toggle = document.getElementById("adminSidebarToggle");

    if (sidebar && toggle) {
        const syncSidebarState = () => {
            toggle.setAttribute("aria-expanded", String(sidebar.classList.contains("open")));
        };

        toggle.addEventListener("click", () => {
            sidebar.classList.toggle("open");
            syncSidebarState();
        });

        document.addEventListener("click", (event) => {
            const isSmallViewport = window.innerWidth <= 1100;
            if (!isSmallViewport || !sidebar.classList.contains("open")) return;
            if (sidebar.contains(event.target) || toggle.contains(event.target)) return;
            sidebar.classList.remove("open");
            syncSidebarState();
        });

        document.addEventListener("keydown", (event) => {
            if (event.key === "Escape" && sidebar.classList.contains("open")) {
                sidebar.classList.remove("open");
                syncSidebarState();
            }
        });

        syncSidebarState();
    }
});
