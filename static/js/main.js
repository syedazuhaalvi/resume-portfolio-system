// ResumeFolio - small client-side helpers (plain JavaScript, no frameworks)
document.addEventListener("DOMContentLoaded", function () {
  // Mobile navigation toggle
  var toggle = document.querySelector("[data-nav-toggle]");
  var nav = document.querySelector("[data-nav]");
  if (toggle && nav) {
    toggle.addEventListener("click", function () { nav.classList.toggle("open"); });
  }

  // Close and auto-hide flash messages
  document.querySelectorAll("[data-flash]").forEach(function (alert) {
    var close = alert.querySelector("[data-flash-close]");
    if (close) close.addEventListener("click", function () { alert.remove(); });
    setTimeout(function () { if (alert.isConnected) alert.remove(); }, 6000);
  });

  // Add a new Education / Experience / Project entry from its <template>
  document.querySelectorAll("[data-add]").forEach(function (button) {
    button.addEventListener("click", function () {
      var kind = button.getAttribute("data-add");
      var tpl = document.getElementById("tpl-" + kind);
      var list = document.querySelector('[data-list="' + kind + '"]');
      if (!tpl || !list) return;
      list.appendChild(tpl.content.cloneNode(true));
      var inputs = list.querySelectorAll("[data-entry]:last-child input");
      if (inputs.length) inputs[0].focus();
    });
  });

  // Remove an entry (works for entries added later too)
  document.addEventListener("click", function (e) {
    var btn = e.target.closest("[data-remove]");
    if (!btn) return;
    var entry = btn.closest("[data-entry]");
    if (entry) entry.remove();
  });

  // Live preview of skills as chips
  var skillsInput = document.querySelector("[data-skills-input]");
  var skillsPreview = document.querySelector("[data-skills-preview]");
  if (skillsInput && skillsPreview) {
    var renderSkills = function () {
      skillsPreview.innerHTML = "";
      skillsInput.value.split(",").forEach(function (s) {
        s = s.trim();
        if (!s) return;
        var chip = document.createElement("span");
        chip.className = "chip";
        chip.textContent = s;   // textContent = safe, no HTML injection
        skillsPreview.appendChild(chip);
      });
    };
    skillsInput.addEventListener("input", renderSkills);
    renderSkills();
  }

  // Character counter for textareas
  document.querySelectorAll("[data-counter-for]").forEach(function (counter) {
    var field = document.getElementById(counter.getAttribute("data-counter-for"));
    if (!field) return;
    var max = field.getAttribute("maxlength");
    var update = function () { counter.textContent = field.value.length + " / " + max; };
    field.addEventListener("input", update);
    update();
  });

  // Download PDF = browser print dialog (choose "Save as PDF")
  document.querySelectorAll("[data-print]").forEach(function (btn) {
    btn.addEventListener("click", function () { window.print(); });
  });

  // Copy portfolio link
  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var input = document.querySelector(btn.getAttribute("data-copy"));
      if (!input) return;
      input.select();
      var done = function () { btn.textContent = "Copied!"; setTimeout(function () { btn.textContent = "Copy"; }, 1500); };
      if (navigator.clipboard) {
        navigator.clipboard.writeText(input.value).then(done, function () { document.execCommand("copy"); done(); });
      } else {
        document.execCommand("copy"); done();
      }
    });
  });

  // Simple form validation with inline messages
  document.querySelectorAll("form[data-validate]").forEach(function (form) {
    form.addEventListener("submit", function (e) {
      var ok = true;
      form.querySelectorAll(".field-error").forEach(function (el) { el.remove(); });
      form.querySelectorAll(".field.invalid").forEach(function (el) { el.classList.remove("invalid"); });

      form.querySelectorAll("input, textarea").forEach(function (input) {
        if (input.type === "hidden" || input.type === "radio" || input.type === "checkbox") return;
        if (input.closest("template")) return;
        var msg = "";
        var value = input.value.trim();
        if (input.required && !value) {
          msg = "This field is required.";
        } else if (input.type === "email" && value && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value)) {
          msg = "Please enter a valid email address.";
        } else if (value && input.minLength > 0 && value.length < input.minLength) {
          msg = "Must be at least " + input.minLength + " characters.";
        } else if (value && input.pattern && !new RegExp("^(?:" + input.pattern + ")$").test(value)) {
          msg = "Use 3-30 lowercase letters, numbers, - or _.";
        } else if (input.dataset.match) {
          var other = form.querySelector("#" + input.dataset.match);
          if (other && other.value !== input.value) msg = "Passwords do not match.";
        }
        if (msg) {
          ok = false;
          var field = input.closest(".field");
          if (field) {
            field.classList.add("invalid");
            var err = document.createElement("span");
            err.className = "field-error";
            err.textContent = msg;
            field.appendChild(err);
          }
        }
      });
      if (!ok) {
        e.preventDefault();
        var first = form.querySelector(".field.invalid input, .field.invalid textarea");
        if (first) first.focus();
      }
    });
  });
});
