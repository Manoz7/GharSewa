
/* =========================================
   GharSewa 2.0
   Authentication JavaScript
========================================= */

(function () {

    "use strict";

    function initializePasswordToggles() {

        const toggles = document.querySelectorAll(
            ".gs-auth-page .gs-password-toggle"
        );

        toggles.forEach(function (button) {

            button.addEventListener("click", function () {

                const targetId = button.dataset.passwordTarget;

                const passwordInput =
                    document.getElementById(targetId);

                const icon = button.querySelector("i");

                if (!passwordInput) {
                    return;
                }

                const isPassword =
                    passwordInput.type === "password";

                passwordInput.type =
                    isPassword ? "text" : "password";

                button.setAttribute(
                    "aria-label",
                    isPassword
                        ? "Hide password"
                        : "Show password"
                );

                button.setAttribute(
                    "aria-pressed",
                    String(isPassword)
                );

                if (icon) {

                    icon.classList.toggle(
                        "bi-eye",
                        !isPassword
                    );

                    icon.classList.toggle(
                        "bi-eye-slash",
                        isPassword
                    );

                }

            });

        });

    }

    if (document.readyState === "loading") {

        document.addEventListener(
            "DOMContentLoaded",
            initializePasswordToggles
        );

    } else {

        initializePasswordToggles();

    }

})();
