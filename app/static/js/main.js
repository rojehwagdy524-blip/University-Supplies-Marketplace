// UniMarket front-end helpers
document.addEventListener("DOMContentLoaded", () => {
  // Auto-dismiss flash messages
  document.querySelectorAll(".flash-stack .alert").forEach((el, i) => {
    setTimeout(() => bootstrap.Alert.getOrCreateInstance(el).close(), 5000 + i * 600);
  });

  // Confirmation for destructive actions
  document.querySelectorAll("form[data-confirm]").forEach((form) => {
    form.addEventListener("submit", (e) => {
      if (!window.confirm(form.dataset.confirm)) e.preventDefault();
    });
  });

  // Live image preview on the sell / edit form
  const input = document.getElementById("image");
  const preview = document.getElementById("image-preview");
  if (input && preview) {
    input.addEventListener("change", () => {
      const file = input.files[0];
      if (!file) return;
      if (file.size > 3 * 1024 * 1024) {
        alert("Image must be smaller than 3 MB.");
        input.value = "";
        return;
      }
      preview.src = URL.createObjectURL(file);
      preview.classList.remove("d-none");
    });
  }

  // Auto-submit selects (sort / status filters)
  document.querySelectorAll("select[data-autosubmit]").forEach((s) =>
    s.addEventListener("change", () => s.form.submit())
  );

  // Cart quantity: submit when changed
  document.querySelectorAll("input[data-autosubmit]").forEach((inp) =>
    inp.addEventListener("change", () => inp.form.submit())
  );

  // Simple client-side check that passwords match
  const pw = document.getElementById("password");
  const cpw = document.getElementById("confirm_password");
  if (pw && cpw) {
    const check = () => cpw.setCustomValidity(pw.value === cpw.value ? "" : "Passwords do not match");
    pw.addEventListener("input", check);
    cpw.addEventListener("input", check);
  }
});
