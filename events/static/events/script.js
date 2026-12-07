
    const darkModeSwitch = document.getElementById("darkModeSwitch");

    const savedTheme = localStorage.getItem("theme") || "light";

    document.documentElement.setAttribute("data-bs-theme", savedTheme);
    darkModeSwitch.checked = savedTheme === "dark";

    darkModeSwitch.addEventListener("change", function () {
        if(darkModeSwitch.checked) {
            document.documentElement.setAttribute("data-bs-theme", "dark");
            localStorage.setItem("theme", "dark");
        } else {
            document.documentElement.setAttribute("data-bs-theme", "light");
            localStorage.setItem("theme", "light");
        }
    });

    $(".save-event-form").on("submit", function (event) {
        event.preventDefault();

        const form = $(this);
        const button = form.find("button");

        button.prop("disabled", true);

        $.ajax({
            url: form.attr("action"),
            type: "POST",
            data: form.serialize(),

            success: function (data) {
                if(data.success) {
                    if(data.saved) {
                        button.removeClass("btn-outline-success");
                        button.addClass("btn-success");
                        button.html('<i class="bi bi-bookmark-fill me-1"></i> Event Saved');
                    } else {
                        button.removeClass("btn-success");
                        button.addClass("btn-outline-success");
                        button.html('<i class="bi bi-bookmark me-1"></i> Save Event');
                    }
                } else {
                    alert("Unable to update event.");
                }
            },

            error: function () {
                alert("Unable to save event.");
            },

            complete: function () {
                button.prop("disabled", false);
            }
        });
    });

    $(".delete-event-form").on("submit", function (event) {
        if (!confirm("Are you sure you want to remove this event and its notes?")) {
            event.preventDefault();
        }
    });
