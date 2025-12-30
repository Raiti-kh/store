document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('.submenu-toggle').forEach(function(toggle) {
        toggle.addEventListener('click', function(e) {
            e.preventDefault();  // Just prevent the flash from going to the link
            e.stopPropagation(); 
            let parent = this.closest('.dropdown-submenu');
            let submenu = parent.querySelector('.dropdown-menu');
            submenu.classList.toggle('show'); // Open/close submenu
        });
    });
});

