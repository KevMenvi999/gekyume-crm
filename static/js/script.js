/*
    This script handles all global interactions for Gekyume CRM.
*/

document.addEventListener('DOMContentLoaded', function () {


    // 1. THEME SWITCHER
    // AI assistance (Google Gemini): explained how to send a POST fetch request with
    //  the CSRF header and sync localStorage on form submit; 
    // I integrated it with my theme switch logic.

    const themeSwitch = document.getElementById('theme-switch');
    if (themeSwitch) {

        // Set the initial state of the switch based on the current theme
        if (document.documentElement.getAttribute('data-bs-theme') === 'dark') {
            themeSwitch.checked = true;
        } else {
            themeSwitch.checked = false;
        }

        themeSwitch.addEventListener('change', function () {
            const isDarkMode = this.checked;

            if (isDarkMode) {
                document.documentElement.setAttribute('data-bs-theme', 'dark');
                localStorage.setItem('theme', 'dark');
            } else {
                document.documentElement.setAttribute('data-bs-theme', 'light');
                localStorage.setItem('theme', 'light');
            }

            // Retrieve the CSRF token from the meta tag
            const csrfToken = document.querySelector('meta[name="csrf-token"]').getAttribute('content');
            // Send the theme preference to the server
            fetch('/update_theme', {
                // Use POST method to send the theme preference
                method: 'POST',
                // Set the content type to JSON
                headers: {
                    'Content-Type': 'application/json',
                    // Include the CSRF token in the headers for security
                    'X-CSRFToken': csrfToken
                },
                // Send the theme preference as JSON in the request body
                body: JSON.stringify({ dark_mode: isDarkMode })
            })
                // Handle the response from the server
                .then(response => response.json())
                // Log the success or failure of the theme update on the server
                .then(data => {
                    if (data.success) {
                        console.log('Theme updated successfully on the server.');
                    } else {
                        console.error('Failed to update theme on the server:', data.message);
                    }
                })
                // Catch any errors that occur during the fetch request
                .catch(error => {
                    console.error('Error while updating theme on the server:', error);
                });
        });
    }

    // 2. SYNC SETTINGS PREFERENCES WITH LOCALSTORAGE (ON SUBMIT)
    const preferencesForm = document.getElementById('preferencesForm');
    if (preferencesForm) {
        preferencesForm.addEventListener('submit', function () {

            const themeSelect = this.querySelector('select[name="dark_mode"]');

            if (themeSelect) {
                const selectedValue = themeSelect.value;
                let themeName;

                if (selectedValue === '1') {
                    themeName = 'dark';
                } else {
                    themeName = 'light';
                }

                localStorage.setItem('theme', themeName);

                document.documentElement.setAttribute('data-bs-theme', themeName);

                const themeSwitch = document.getElementById('theme-switch');
                if (themeSwitch) {
                    if (themeName === 'dark') {
                        themeSwitch.checked = true;
                    } else {
                        themeSwitch.checked = false;
                    }
                }
            }
        });
    }

    // 3. TABLE AND CARDS SEARCH FUNCTIONALITY
    // AI assistance (Google Gemini): showed how to generalize my table search filter into
    //  a reusable function for Bootstrap cards; 
    // I implemented filterData() across the views.
    function filterData(inputId, itemsSelector) {
        const searchInput = document.getElementById(inputId);
        const items = document.querySelectorAll(itemsSelector);

        if (searchInput) {
            searchInput.addEventListener('input', () => {
                const filterText = searchInput.value.toLowerCase().trim();

                items.forEach(item => {
                    const itemText = item.textContent.toLowerCase();
                    if (itemText.includes(filterText)) {
                        item.style.display = '';
                    } else {
                        item.style.display = 'none';
                    }
                });
            });
        }
    }

    // call the function for orders and movements
    filterData('searchInput', '#tableBody tr');
    // Call the function for clients
    filterData('clientSearch', '.client-item');
    // Call the function for products
    filterData('productSearch', '.product-item');
    // Call the function for leads
    filterData('leadSearch', '.lead-item');



    // 4. COPY CREDENTIALS TO CLIPBOARD (MODALS)
    // AI assistance (Google Gemini): explained event delegation and the navigator.clipboard API; 
    // I adapted the example to build the password copy button.

    document.addEventListener('click', function (event) {
        // Check if the clicked element is a copy button or inside a copy button
        const copyBtn = event.target.closest('.btn-copy-creds');

        if (!copyBtn) return; // if not a copy button, exit

        const targetId = copyBtn.getAttribute('data-target');
        const inputElement = document.getElementById(targetId);

        if (!inputElement) return;

        // copy the value of the input to the clipboard
        navigator.clipboard.writeText(inputElement.value).then(() => {
            const originalHTML = copyBtn.innerHTML;

            copyBtn.innerHTML = '<i class="bi bi-check2"></i> Copied!';
            copyBtn.classList.replace('btn-outline-info', 'btn-success');

            setTimeout(() => {
                copyBtn.innerHTML = originalHTML;
                copyBtn.classList.replace('btn-success', 'btn-outline-info');
            }, 2000);
        }).catch(err => {
            console.error('Error copying to clipboard:', err);
        });
    });


    // 5. TOOLTIP INITIALIZATION BOOTSTRAP
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]')
    const tooltipList = [...tooltipTriggerList].map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl))


    // 6. PASSWORD TOGGLE FUNCTIONALITY
    const togglePasswordBtns = document.querySelectorAll('.toggle-password-btn');

    togglePasswordBtns.forEach(button => {
        button.addEventListener('click', function () {

            // Get the target input field using the data-target attribute
            const targetId = this.getAttribute('data-target');
            const targetInput = document.getElementById(targetId);

            // If the target input field exists, toggle its type and the icon
            if (targetInput) {
                const icon = this.querySelector('i');

                // If the input is hidden, show it
                if (targetInput.type === 'password') {
                    targetInput.type = 'text';
                    icon.classList.remove('bi-eye');
                    icon.classList.add('bi-eye-slash');
                    // If the input is visible, hide it
                } else {
                    targetInput.type = 'password';
                    icon.classList.remove('bi-eye-slash');
                    icon.classList.add('bi-eye');
                }
            }
        });
    });


    // 7. PDF GENERATION (INVOICE)
    // AI assistance (Google Gemini): suggested using the html2canvas onclone 
    // callback to force light theme during PDF export; 
    // I added it to fix dark mode invoice rendering.
    const downloadPdfBtn = document.getElementById('downloadPdfBtn');

    if (downloadPdfBtn) {
        downloadPdfBtn.addEventListener('click', function () {
            const invoiceElement = document.getElementById('invoiceContent');
            const originalBtnHTML = downloadPdfBtn.innerHTML;

            downloadPdfBtn.innerHTML = '<i class="bi bi-hourglass-split me-2"></i> Generating...';
            downloadPdfBtn.disabled = true;

            // Generate the PDF using html2pdf
            html2pdf().set({
                margin: 0.4,
                filename: 'Gekyume_Invoice.pdf',
                image: { type: 'jpeg', quality: 0.98 },
                html2canvas: {
                    scale: 2,
                    useCORS: true,
                    // Set the theme to light for the PDF generation to ensure consistent appearance
                    onclone: function (clonedDoc) {
                        clonedDoc.documentElement.setAttribute('data-bs-theme', 'light');
                    }
                },
                jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' }
            }).from(invoiceElement).save().then(() => {

                downloadPdfBtn.innerHTML = originalBtnHTML;
                downloadPdfBtn.disabled = false;

            }).catch(err => {
                console.error("PDF Error: ", err);
                downloadPdfBtn.innerHTML = originalBtnHTML;
                downloadPdfBtn.disabled = false;
            });
        });
    }


    // 8. Auto-dismiss success alerts after 4 seconds
    setTimeout(function() {
        const successAlerts = document.querySelectorAll('.alert.alert-success');
        
        successAlerts.forEach(function(alertNode) {
            const alert = new bootstrap.Alert(alertNode);
            alert.close();
        });
    }, 4000);

});
