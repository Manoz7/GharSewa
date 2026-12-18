
// =========================================
// GharSewa 2.0
// Profile Management
// =========================================

document.addEventListener("DOMContentLoaded", function () {

    "use strict";


    // =====================================
    // Image Preview Function
    // =====================================

    function setupImagePreview(
        inputId,
        previewIds,
        fallbackIds,
        fileNameId
    ) {

        const input = document.getElementById(inputId);
        const fileName = document.getElementById(fileNameId);

        if (!input) {
            return;
        }

        const previews = previewIds
            .map(id => document.getElementById(id))
            .filter(Boolean);

        const fallbacks = fallbackIds
            .map(id => document.getElementById(id))
            .filter(Boolean);

        const originalPreviews = previews.map(preview => ({
            src: preview.getAttribute("src"),
            hidden: preview.hidden
        }));

        const originalFallbacks = fallbacks.map(
            fallback => fallback.hidden
        );

        let currentObjectURL = null;
        let selectionVersion = 0;


        // Release temporary image URL

        function releasePreview() {

            if (currentObjectURL) {

                URL.revokeObjectURL(currentObjectURL);

                currentObjectURL = null;

            }

        }


        // Restore original image

        function restorePreview() {

            selectionVersion++;

            releasePreview();

            previews.forEach(function (preview, index) {

                const original = originalPreviews[index];

                if (original.src) {

                    preview.setAttribute("src", original.src);

                } else {

                    preview.removeAttribute("src");

                }

                preview.hidden = original.hidden;

            });

            fallbacks.forEach(function (fallback, index) {

                fallback.hidden = originalFallbacks[index];

            });

        }


        // Display file information

        function showMessage(message, isError = false) {

            if (!fileName) {
                return;
            }

            fileName.textContent = message;

            fileName.classList.toggle("is-error", isError);

        }


        // Handle selected file

        input.addEventListener("change", function () {

            restorePreview();

            const file = input.files[0];

            if (!file) {

                showMessage("");

                return;

            }


            // Basic client-side file validation

            if (!file.type.startsWith("image/")) {

                input.value = "";

                showMessage(
                    "Please select a valid image file.",
                    true
                );

                return;

            }


            // Create temporary image preview

            currentObjectURL = URL.createObjectURL(file);

            const selectedURL = currentObjectURL;
            const version = selectionVersion;

            const testImage = new Image();

            testImage.onload = function () {

                if (version !== selectionVersion) {
                    return;
                }

                previews.forEach(function (preview) {

                    preview.src = selectedURL;

                    preview.hidden = false;

                });

                fallbacks.forEach(function (fallback) {

                    fallback.hidden = true;

                });

                showMessage(
                    "Selected: " + file.name
                );

            };

            testImage.onerror = function () {

                if (version !== selectionVersion) {
                    return;
                }

                restorePreview();

                input.value = "";

                showMessage(
                    "This image could not be opened.",
                    true
                );

            };

            testImage.src = selectedURL;

        });


        // Restore previews when form is reset

        if (input.form) {

            input.form.addEventListener("reset", function () {

                restorePreview();

                showMessage("");

            });

        }

    }


    // =====================================
    // Profile Picture Preview
    // =====================================

    setupImagePreview(

        "image",

        [
            "profileImagePreview",
            "sidebarProfilePreview"
        ],

        [
            "profileImageFallback",
            "sidebarProfileFallback"
        ],

        "profileImageName"

    );


    // =====================================
    // Certificate Preview
    // =====================================

    setupImagePreview(

        "cert",

        [
            "certificatePreview"
        ],

        [
            "certificateFallback"
        ],

        "certificateFileName"

    );

});
