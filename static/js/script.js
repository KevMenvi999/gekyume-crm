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

    
    // 2. TABLE SEARCH FILTER 
    
    const searchInput = document.getElementById('searchInput');
    const rows = document.querySelectorAll('#tableBody tr'); 

    if (searchInput) {
        searchInput.addEventListener('input', () => {
            const filterText = searchInput.value.toLowerCase();

            rows.forEach(row => {
                const rowText = row.textContent.toLowerCase();
                if (rowText.includes(filterText)) {
                    row.style.display = ''; 
                } else {
                    row.style.display = 'none'; 
                }
            });
        });
    }

    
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
    
});