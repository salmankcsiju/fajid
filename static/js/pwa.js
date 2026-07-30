/**
 * Fajid Asset Management System - PWA & Service Worker Manager
 */

(function () {
  let deferredInstallPrompt = null;
  let newWorkerWaiting = null;
  let formModified = false;

  // Track unsaved form changes
  window.addEventListener('beforeunload', function (e) {
    if (formModified) {
      e.preventDefault();
      e.returnValue = '';
    }
  });

  document.addEventListener('input', function (e) {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA' || e.target.tagName === 'SELECT') {
      formModified = true;
    }
  });

  document.addEventListener('submit', function () {
    formModified = false;
  });

  // 1. Service Worker Registration & Update Flow
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function () {
      navigator.serviceWorker.register('/service-worker.js', { scope: '/' })
        .then(registration => {

          console.log('[Fajid PWA] Service Worker registered with scope:', registration.scope);

          // Check if there is already a waiting service worker
          if (registration.waiting) {
            newWorkerWaiting = registration.waiting;
            showUpdateNotification();
          }

          // Listen for new service worker installation
          registration.onupdatefound = () => {
            const installingWorker = registration.installing;
            if (installingWorker) {
              installingWorker.onstatechange = () => {
                if (installingWorker.state === 'installed' && navigator.serviceWorker.controller) {
                  newWorkerWaiting = installingWorker;
                  showUpdateNotification();
                }
              };
            }
          };
        })
        .catch(error => {
          console.error('[Fajid PWA] Service Worker registration failed:', error);
        });

      // Reload page when new service worker takes control
      let refreshing = false;
      navigator.serviceWorker.addEventListener('controllerchange', () => {
        if (!refreshing) {
          refreshing = true;
          window.location.reload();
        }
      });
    });
  }

  function showUpdateNotification() {
    const updateContainer = document.getElementById('pwa-update-toast');
    if (updateContainer) {
      updateContainer.style.display = 'block';
    }
  }

  // Handle Update Now click
  window.triggerPwaUpdate = function () {
    if (formModified) {
      if (!confirm("You have unsaved changes in your form. Are you sure you want to update and reload now?")) {
        return;
      }
    }

    if (newWorkerWaiting) {
      newWorkerWaiting.postMessage({ type: 'SKIP_WAITING' });
    } else {
      window.location.reload();
    }
  };

  // 2. PWA Installation Prompt Logic
  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferredInstallPrompt = e;

    const installDismissed = localStorage.getItem('fajid_pwa_install_dismissed') === 'true';
    if (!installDismissed && !isStandaloneMode()) {
      showInstallButtons();
    }
  });

  function isStandaloneMode() {
    return window.matchMedia('(display-mode: standalone)').matches || window.navigator.standalone === true;
  }

  function showInstallButtons() {
    const installBtns = document.querySelectorAll('.pwa-install-btn');
    installBtns.forEach(btn => {
      btn.style.display = 'inline-flex';
    });
    const installBanner = document.getElementById('pwa-install-banner');
    if (installBanner) {
      installBanner.style.display = 'flex';
    }
  }

  window.promptPwaInstall = function () {
    if (deferredInstallPrompt) {
      deferredInstallPrompt.prompt();
      deferredInstallPrompt.userChoice.then((choiceResult) => {
        if (choiceResult.outcome === 'accepted') {
          console.log('[Fajid PWA] User accepted install prompt.');
        } else {
          console.log('[Fajid PWA] User dismissed install prompt.');
          localStorage.setItem('fajid_pwa_install_dismissed', 'true');
        }
        deferredInstallPrompt = null;
        hideInstallButtons();
      });
    } else {
      // Check if iOS or show instruction modal
      const isIOS = /iPad|iPhone|iPod/.test(navigator.userAgent) && !window.MSStream;
      if (isIOS) {
        alert("To install Fajid on iOS:\n1. Tap the Share button in Safari\n2. Scroll down and tap 'Add to Home Screen'");
      } else {
        alert("PWA installation option is available via your browser menu ('Install app' or 'Add to Home Screen').");
      }
    }
  };

  function hideInstallButtons() {
    const installBtns = document.querySelectorAll('.pwa-install-btn');
    installBtns.forEach(btn => {
      btn.style.display = 'none';
    });
    const installBanner = document.getElementById('pwa-install-banner');
    if (installBanner) {
      installBanner.style.display = 'none';
    }
  }

  window.dismissPwaInstall = function () {
    localStorage.setItem('fajid_pwa_install_dismissed', 'true');
    hideInstallButtons();
  };

  // 3. Online / Offline Connection Status Detector
  function updateOnlineStatus() {
    const isOnline = navigator.onLine;
    const offlineBar = document.getElementById('offline-status-bar');
    const onlineBadges = document.querySelectorAll('.pwa-online-status-badge');

    if (offlineBar) {
      offlineBar.style.display = isOnline ? 'none' : 'block';
    }

    onlineBadges.forEach(badge => {
      if (isOnline) {
        badge.className = 'badge bg-success pwa-online-status-badge';
        badge.innerHTML = '<i class="bi bi-wifi me-1"></i> Online';
      } else {
        badge.className = 'badge bg-danger pwa-online-status-badge';
        badge.innerHTML = '<i class="bi bi-wifi-off me-1"></i> Offline';
      }
    });

    if (!isOnline) {
      console.warn('[Fajid PWA] Network connection lost. Offline mode active.');
    }
  }

  window.addEventListener('online', updateOnlineStatus);
  window.addEventListener('offline', updateOnlineStatus);
  document.addEventListener('DOMContentLoaded', updateOnlineStatus);
})();
