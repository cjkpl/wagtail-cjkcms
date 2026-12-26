// The module is evaluated once, even with multiple share dialogs on the page.
document.addEventListener("click", (event) => {
    const trigger = event.target.closest("[data-share-button]");
    if (!trigger) return;
    const dialog = document.getElementById(trigger.dataset.shareButton || "cjkcms-share-popup");
    if (!dialog?.matches("dialog.cjkcms-share-popup")) return;
    event.preventDefault();
    dialog.querySelector('[role="status"]').textContent = "";
    dialog.showModal();
});

for (const dialog of document.querySelectorAll("dialog.cjkcms-share-popup")) {
    dialog.addEventListener("click", (event) => {
        if (event.target === dialog) dialog.close();
    });

    const input = dialog.querySelector("input[readonly]");
    const status = dialog.querySelector('[role="status"]');
    dialog.querySelector("[data-copy-link]").addEventListener("click", async () => {
        try {
            await navigator.clipboard.writeText(input.value);
            status.textContent = status.dataset.copied;
        } catch {
            input.focus();
            input.select();
            status.textContent = status.dataset.manual;
        }
    });
}
