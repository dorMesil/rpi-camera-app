
      (function () {
        window.__APP_BOOTSTRAPPED = false;
        setTimeout(function () {
          if (window.__APP_BOOTSTRAPPED) {
            return;
          }
          var msg = document.getElementById("config-msg");
          if (msg) {
            msg.textContent =
              "Settings UI failed to initialize (likely browser compatibility issue). Try Chrome/Edge or update browser.";
          }
        }, 2500);
      })();
    