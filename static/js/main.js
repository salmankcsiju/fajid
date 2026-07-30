/**
 * FAJID ASSET MANAGEMENT SYSTEM - MOBILE RESPONSIVE UI CONTROLLER
 */

document.addEventListener('DOMContentLoaded', function () {
  const appContainer = document.getElementById('app-container');
  const sidebarToggleBtn = document.getElementById('sidebar-toggle-btn');
  const mobileMenuBtn = document.getElementById('mobile-menu-btn');
  const sidebarOverlay = document.getElementById('sidebar-overlay');
  const globalSearchInput = document.getElementById('global-search-input');
  const globalSearchDropdown = document.getElementById('global-search-dropdown');

  // 1. Desktop Sidebar Collapse Toggle
  if (sidebarToggleBtn) {
    sidebarToggleBtn.addEventListener('click', function () {
      appContainer.classList.toggle('sidebar-collapsed');
      localStorage.setItem('fajid_sidebar_collapsed', appContainer.classList.contains('sidebar-collapsed'));
    });
  }

  // Restore Desktop Sidebar State
  if (localStorage.getItem('fajid_sidebar_collapsed') === 'true' && window.innerWidth >= 992) {
    appContainer.classList.add('sidebar-collapsed');
  }

  // 2. Mobile Drawer Open Toggle
  if (mobileMenuBtn) {
    mobileMenuBtn.addEventListener('click', function (e) {
      e.stopPropagation();
      appContainer.classList.toggle('mobile-sidebar-open');
    });
  }

  // 3. Close Mobile Drawer when Overlay is Clicked
  if (sidebarOverlay) {
    sidebarOverlay.addEventListener('click', function () {
      appContainer.classList.remove('mobile-sidebar-open');
    });
  }

  // Close Mobile Drawer on Nav Link Click
  const mobileNavLinks = document.querySelectorAll('#sidebar .nav-link');
  mobileNavLinks.forEach(link => {
    link.addEventListener('click', function () {
      if (window.innerWidth < 992) {
        appContainer.classList.remove('mobile-sidebar-open');
      }
    });
  });

  // 4. Live Global Search Dropdown Handler
  if (globalSearchInput && globalSearchDropdown) {
    let debounceTimer;

    globalSearchInput.addEventListener('input', function () {
      clearTimeout(debounceTimer);
      const query = this.value.trim();

      if (query.length < 2) {
        globalSearchDropdown.style.display = 'none';
        globalSearchDropdown.innerHTML = '';
        return;
      }

      debounceTimer = setTimeout(() => {
        fetch(`/search/?q=${encodeURIComponent(query)}&format=json`, {
          headers: {
            'X-Requested-With': 'XMLHttpRequest'
          }
        })
          .then(res => res.json())
          .then(data => {
            if (data.results && data.results.length > 0) {
              let html = '<div class="list-group list-group-flush">';
              data.results.forEach(item => {
                html += `
                  <a href="${item.url}" class="list-group-item list-group-item-action py-2 px-3">
                    <div class="d-flex align-items-center">
                      <i class="bi ${item.icon} text-primary fs-5 me-2"></i>
                      <div>
                        <div class="fw-bold small text-dark">${item.title}</div>
                        <div class="extra-small text-muted">${item.subtitle}</div>
                      </div>
                    </div>
                  </a>
                `;
              });
              html += '</div>';
              globalSearchDropdown.innerHTML = html;
              globalSearchDropdown.style.display = 'block';
            } else {
              globalSearchDropdown.innerHTML = '<div class="p-3 text-center text-muted extra-small">No matching records found.</div>';
              globalSearchDropdown.style.display = 'block';
            }
          })
          .catch(() => {
            globalSearchDropdown.style.display = 'none';
          });
      }, 250);
    });

    document.addEventListener('click', function (e) {
      if (!globalSearchInput.contains(e.target) && !globalSearchDropdown.contains(e.target)) {
        globalSearchDropdown.style.display = 'none';
      }
    });
  }
});
