import "js/bootstrap/collapse";

// EmailOctopus replaces its script with the form, so watch for the inserted form.
document.addEventListener("DOMContentLoaded", () => {
  for (const wrapper of document.querySelectorAll(".newsletter-form-wrapper")) {
    const labelSubmit = () => {
      const submit = wrapper.querySelector('form.emailoctopus-form input[type="submit"]');
      if (!submit) return false;
      if (wrapper.dataset.submitLabel) submit.value = wrapper.dataset.submitLabel;
      return true;
    };
    if (labelSubmit()) continue;

    const observer = new MutationObserver(() => {
      if (labelSubmit()) observer.disconnect();
    });
    observer.observe(wrapper, { childList: true, subtree: true });
  }
});
