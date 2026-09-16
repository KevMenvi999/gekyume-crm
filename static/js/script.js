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




    /* Script to find or filter movements from movements.html page */

    /* capture the search input and table body */
    const searchInput = document.getElementById('searchInput')
    /* it returns a NodeList of all the tr elements inside the table body */
    const rows = tableBody.querySelectorAll('#tableBody tr')

    if (searchInput) {
        searchInput.addEventListener('input', () => {
            const filterText = searchInput.value.toLowerCase();
            
            rows.forEach(row => {
                /* get the text content of the row and convert it to lowercase for case-insensitive comparison */
                const rowText = row.textContent.toLowerCase();
                /* check if the row text includes the filter text */
                if (rowText.includes(filterText)) {
                    row.style.display = ''; // Show the row
                } else {
                    row.style.display = 'none'; // Hide the row
                }
            });
        });
    }


});
