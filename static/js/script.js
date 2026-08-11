/*
    This script handles the theme switching functionality for the website.
*/

// Wait for the DOM to be fully loaded before executing the script
document.addEventListener('DOMContentLoaded', function () {

    const themeSwitch = document.getElementById('theme-switch');
    // Check if the theme switch element exists
    if (!themeSwitch) {
        return;
    }

    const currentTheme = localStorage.getItem('theme');
    // Set the initial theme based on the saved preference in localStorage
    if (currentTheme === 'dark') {
        document.documentElement.setAttribute('data-bs-theme', 'dark');
        themeSwitch.checked = true;
    } else {
        document.documentElement.setAttribute('data-bs-theme', 'light');
        themeSwitch.checked = false;
    }
    // Add an event listener to the theme switch checkbox to handle theme changes
    themeSwitch.addEventListener('change', function () {
        if (this.checked) {
            document.documentElement.setAttribute('data-bs-theme', 'dark');
            localStorage.setItem('theme', 'dark');
        } else {
            document.documentElement.setAttribute('data-bs-theme', 'light');
            localStorage.setItem('theme', 'light');
        }
    });

});

