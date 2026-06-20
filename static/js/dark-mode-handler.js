(function () {
  const THEME_KEY = "theme";
  const LIGHT = "light";
  const DARK = "dark";

  function getStoredTheme() {
    try {
      return localStorage.getItem(THEME_KEY) === DARK ? DARK : LIGHT;
    } catch (error) {
      return LIGHT;
    }
  }

  function storeTheme(theme) {
    try {
      localStorage.setItem(THEME_KEY, theme);
    } catch (error) {}
  }

  function applyTheme(theme) {
    const isDark = theme === DARK;
    document.body.classList.toggle("dark-page", isDark);
    document.body.classList.toggle("bg-gray-100", !isDark);

    const indicator = document.getElementById("theme-indicator");
    if (indicator) {
      indicator.classList.toggle("ri-moon-line", !isDark);
      indicator.classList.toggle("ri-sun-line", isDark);
    }

    const switchButton = document.getElementById("theme-switch");
    if (switchButton) {
      switchButton.setAttribute("aria-pressed", String(isDark));
      switchButton.setAttribute("title", isDark ? "Switch to light mode" : "Switch to dark mode");
    }
  }

  function setTheme(theme) {
    storeTheme(theme);
    applyTheme(theme);
  }

  document.addEventListener("DOMContentLoaded", function () {
    applyTheme(getStoredTheme());

    const switchButton = document.getElementById("theme-switch");
    if (!switchButton) return;

    switchButton.addEventListener("click", function () {
      setTheme(document.body.classList.contains("dark-page") ? LIGHT : DARK);
    });
  });

  window.addEventListener("storage", function (event) {
    if (event.key === THEME_KEY) {
      applyTheme(event.newValue === DARK ? DARK : LIGHT);
    }
  });
})();
