
/* =========================================
   AGRITRACK - MAIN JAVASCRIPT
   ========================================= */

document.addEventListener("DOMContentLoaded", function () {

    // 1. MOBILE SIDEBAR TOGGLE
    const menuToggle = document.querySelector(".menu-toggle");
    const sidebar = document.querySelector(".sidebar");

    if (menuToggle && sidebar) {
        menuToggle.addEventListener("click", function () {
            sidebar.classList.toggle("open");
        });

        document.addEventListener("click", function (event) {
            if (
                window.innerWidth <= 768 &&
                !sidebar.contains(event.target) &&
                !menuToggle.contains(event.target)
            ) {
                sidebar.classList.remove("open");
            }
        });
    }

    // 2. TABLE SEARCH
    const searchInput = document.getElementById("tableSearch");

    if (searchInput) {
        searchInput.addEventListener("input", function () {
            const filter = this.value.toLowerCase();
            const table = document.querySelector("table");

            if (!table) return;

            const rows = table.querySelectorAll("tbody tr");

            rows.forEach(function (row) {
                const text = row.textContent.toLowerCase();

                row.style.display = text.includes(filter)
                    ? ""
                    : "none";
            });
        });
    }

    // 3. AUTO DISMISS ALERTS
    const alerts = document.querySelectorAll(
        ".alert"
    );

    alerts.forEach(function (alert) {
        setTimeout(function () {
            alert.style.transition = "opacity 0.5s ease";
            alert.style.opacity = "0";

            setTimeout(function () {
                alert.remove();
            }, 500);

        }, 4000);
    });

    // 4. DELETE CONFIRMATION
    const deleteButtons = document.querySelectorAll(
        ".delete-btn, [data-confirm]"
    );

    deleteButtons.forEach(function (button) {
        button.addEventListener("click", function (event) {
            const message =
                button.getAttribute("data-confirm") ||
                "Are you sure you want to delete this record?";

            if (!confirm(message)) {
                event.preventDefault();
            }
        });
    });

    // 5. ACTIVE NAVIGATION
    const currentPath = window.location.pathname;

    document.querySelectorAll(".nav-link").forEach(function (link) {
        const linkPath = new URL(
            link.href,
            window.location.origin
        ).pathname;

        if (linkPath === currentPath) {
            link.classList.add("active");
        }
    });

    // 6. CLOSE SIDEBAR AFTER NAVIGATION ON MOBILE
    document.querySelectorAll(".nav-link").forEach(function (link) {
        link.addEventListener("click", function () {
            if (window.innerWidth <= 768 && sidebar) {
                sidebar.classList.remove("open");
            }
        });
    });

    console.log("AgriTrack JavaScript loaded successfully.");

});
