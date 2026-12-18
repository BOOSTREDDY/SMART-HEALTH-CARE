// Smart Healthcare - small helper scripts

document.addEventListener("DOMContentLoaded", function () {

    // 1. Symptom page: search box + selected counter
    var searchBox = document.getElementById("symptom-search");
    var chips = document.querySelectorAll("#symptom-grid .chip");
    var counter = document.getElementById("selected-count");

    function updateCount() {
        if (!counter) return;
        counter.textContent = document.querySelectorAll("#symptom-grid input:checked").length;
    }

    if (searchBox) {
        searchBox.addEventListener("input", function () {
            var text = searchBox.value.trim().toLowerCase();
            chips.forEach(function (chip) {
                chip.style.display = chip.dataset.name.indexOf(text) !== -1 ? "" : "none";
            });
        });
        chips.forEach(function (chip) {
            chip.addEventListener("change", updateCount);
        });
    }

    // 2. "Use my current location" button (browser geolocation)
    var locateBtn = document.getElementById("locate-btn");
    if (locateBtn) {
        locateBtn.addEventListener("click", function () {
            var status = document.getElementById("locate-status");
            if (!navigator.geolocation) {
                status.textContent = "Your browser does not support location.";
                return;
            }
            status.textContent = "Finding your location...";
            navigator.geolocation.getCurrentPosition(
                function (pos) {
                    document.getElementById("lat").value = pos.coords.latitude;
                    document.getElementById("lon").value = pos.coords.longitude;
                    status.textContent = "Location saved. Nearest hospitals will come first.";
                },
                function () {
                    status.textContent = "Could not get location. Type your city instead.";
                }
            );
        });
    }

    // 3. Compare checkboxes: allow only 3
    var compareBoxes = document.querySelectorAll(".compare-box");
    compareBoxes.forEach(function (box) {
        box.addEventListener("change", function () {
            var checked = document.querySelectorAll(".compare-box:checked");
            if (checked.length > 3) {
                box.checked = false;
                alert("You can compare up to 3 hospitals.");
            }
        });
    });

    // 4. Ask before deleting (admin)
    document.querySelectorAll("form[data-confirm]").forEach(function (form) {
        form.addEventListener("submit", function (e) {
            if (!confirm(form.dataset.confirm)) e.preventDefault();
        });
    });
});
