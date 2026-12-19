/**
 * Theme & Interface Controls - AI-Driven Campus Information & Student Support System
 */

// Initialize Theme on Page Load
document.addEventListener("DOMContentLoaded", () => {
    const savedTheme = localStorage.getItem("college-support-theme") || "light";
    setTheme(savedTheme);
});

// Set Theme function
function setTheme(theme) {
    document.documentElement.setAttribute("data-bs-theme", theme);
    localStorage.setItem("college-support-theme", theme);
    
    // Update theme icon on the toggle button
    const themeIcon = document.getElementById("themeIcon");
    if (themeIcon) {
        if (theme === "dark") {
            themeIcon.className = "bi bi-sun-fill text-warning";
        } else {
            themeIcon.className = "bi bi-moon-fill";
        }
    }
}

// Toggle Theme Handler
function toggleTheme() {
    const currentTheme = document.documentElement.getAttribute("data-bs-theme");
    const newTheme = currentTheme === "dark" ? "light" : "dark";
    setTheme(newTheme);
}

// Mobile Sidebar Drawer Toggle
function toggleSidebar() {
    const sidebar = document.getElementById("appSidebar");
    if (sidebar) {
        sidebar.classList.toggle("show");
    }
}

// Close mobile sidebar when clicking main container
document.addEventListener("click", (event) => {
    const sidebar = document.getElementById("appSidebar");
    const toggleBtn = document.querySelector(".btn-toggle-sidebar");
    
    if (sidebar && sidebar.classList.contains("show")) {
        // If click is outside sidebar and not on the hamburger button
        if (!sidebar.contains(event.target) && (!toggleBtn || !toggleBtn.contains(event.target))) {
            sidebar.classList.remove("show");
        }
    }
});
