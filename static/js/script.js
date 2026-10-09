/*
    This script handles all global interactions for Gekyume CRM.
*/

document.addEventListener('DOMContentLoaded', function () {

    
    // 1. THEME SWITCHER
    
    const themeSwitch = document.getElementById('theme-switch');
    if (themeSwitch) {
        const currentTheme = localStorage.getItem('theme');
        if (currentTheme === 'dark') {
            document.documentElement.setAttribute('data-bs-theme', 'dark');
            themeSwitch.checked = true;
        } else {
            document.documentElement.setAttribute('data-bs-theme', 'light');
            themeSwitch.checked = false;
        }
        
        themeSwitch.addEventListener('change', function () {
            if (this.checked) {
                document.documentElement.setAttribute('data-bs-theme', 'dark');
                localStorage.setItem('theme', 'dark');
            } else {
                document.documentElement.setAttribute('data-bs-theme', 'light');
                localStorage.setItem('theme', 'light');
            }
        });
    }

    
    // 2. TABLE AND CARDS SEARCH FUNCTIONALITY
    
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


    
    // 3. COPY CREDENTIALS TO CLIPBOARD (MODALS)

    document.addEventListener('click', function(event) {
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


    // 4. TOOLTIP INITIALIZATION BOOTSTRAP
    const tooltipTriggerList = document.querySelectorAll('[data-bs-toggle="tooltip"]')
    const tooltipList = [...tooltipTriggerList].map(tooltipTriggerEl => new bootstrap.Tooltip(tooltipTriggerEl))


    // 5. PASSWORD TOGGLE FUNCTIONALITY
    const togglePasswordBtns = document.querySelectorAll('.toggle-password-btn');

    togglePasswordBtns.forEach(button => {
        button.addEventListener('click', function() {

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
    
});