document.addEventListener("DOMContentLoaded", () => {
    const sidebar = document.getElementById("sidebar");
    const toggleButton = document.getElementById("sidebarToggle");

    if (toggleButton && sidebar) {
        const syncSidebarState = () => {
            toggleButton.setAttribute("aria-expanded", String(sidebar.classList.contains("open")));
        };

        toggleButton.addEventListener("click", () => {
            sidebar.classList.toggle("open");
            syncSidebarState();
        });

        document.addEventListener("click", (event) => {
            const isSmallViewport = window.innerWidth <= 1100;
            if (!isSmallViewport || !sidebar.classList.contains("open")) return;
            if (sidebar.contains(event.target) || toggleButton.contains(event.target)) return;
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

    document.querySelectorAll("[data-confirm]").forEach((element) => {
        element.addEventListener("click", (event) => {
            const message = element.getAttribute("data-confirm");
            if (!window.confirm(message)) {
                event.preventDefault();
            }
        });
    });

    document.addEventListener("keydown", (event) => {
        if (event.key !== "Enter" || event.ctrlKey || event.metaKey || event.altKey) return;

        const field = event.target;
        if (!field.matches("input, select, textarea")) return;
        if (field.type === "button" || field.type === "submit" || field.type === "checkbox" || field.type === "radio") return;
        if (field.tagName === "TEXTAREA" && event.shiftKey) return;

        const form = field.form;
        if (!form) return;

        event.preventDefault();
        const focusableFields = Array.from(
            form.querySelectorAll("input, select, textarea, button[type='submit']")
        ).filter((candidate) => {
            const style = window.getComputedStyle(candidate);
            return !candidate.disabled && candidate.offsetParent !== null && style.visibility !== "hidden";
        });

        const index = focusableFields.indexOf(field);
        const nextField = focusableFields[index + 1];
        if (nextField) {
            nextField.focus();
            if (typeof nextField.select === "function" && nextField.matches("input:not([type='date']), textarea")) {
                nextField.select();
            }
        }
    });
});
