for (const form of document.querySelectorAll("[data-catalog-filters]")) {
    form.addEventListener("change", () => form.requestSubmit());
    form.querySelector("[data-filter-submit]").hidden = true;
}

for (const control of document.querySelectorAll("[data-quantity-control]")) {
    const input = control.querySelector("input");
    const decrease = control.querySelector("[data-decrease]");
    const increase = control.querySelector("[data-increase]");

    function updateButtons() {
        decrease.disabled = input.valueAsNumber <= Number(input.min);
        increase.disabled = input.valueAsNumber >= Number(input.max);
    }

    decrease.addEventListener("click", () => {
        input.stepDown();
        updateButtons();
    });
    increase.addEventListener("click", () => {
        input.stepUp();
        updateButtons();
    });
    input.addEventListener("input", updateButtons);
    decrease.hidden = false;
    increase.hidden = false;
    control.classList.add("quantity-control--enhanced");
    updateButtons();
}

for (const button of document.querySelectorAll("[data-dismiss-message]")) {
    button.addEventListener("click", () => button.closest(".notification").remove());
    button.hidden = false;
}

const siteHeader = document.querySelector("[data-site-header]");

if (siteHeader) {
    const disclosures = siteHeader.querySelectorAll("details");
    const search = siteHeader.querySelector(".header-search");
    const menu = siteHeader.querySelector("[data-header-menu]");

    function closeOutsideDisclosures(event) {
        for (const disclosure of disclosures) {
            if (disclosure.open && !disclosure.contains(event.target)) disclosure.open = false;
        }
    }

    document.addEventListener("click", closeOutsideDisclosures);
    document.addEventListener("focusin", closeOutsideDisclosures);

    search.querySelector("summary").addEventListener("click", (event) => {
        if (search.open) return;
        event.preventDefault();
        search.open = true;
        search.querySelector("input").focus({ preventScroll: true });
    });

    menu.addEventListener("click", (event) => {
        if (event.target.closest("a")) menu.open = false;
    });

    siteHeader.addEventListener("keydown", (event) => {
        if (event.key !== "Escape") return;
        const disclosure = event.target.closest("details[open]");
        if (!disclosure) return;
        event.preventDefault();
        disclosure.open = false;
        disclosure.querySelector("summary").focus({ preventScroll: true });
    });
}

const newsletterForm = document.querySelector("[data-newsletter-form]");

if (newsletterForm) {
    const submit = newsletterForm.querySelector("button");
    const status = newsletterForm.querySelector("[role=status]");

    newsletterForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        if (submit.disabled) return;
        submit.disabled = true;
        status.textContent = "";
        status.removeAttribute("data-error");
        try {
            const response = await fetch(newsletterForm.action, {
                method: "POST",
                headers: { Accept: "application/json" },
                body: new FormData(newsletterForm),
            });
            const { message } = await response.json();
            status.textContent = message;
            status.toggleAttribute("data-error", !response.ok);
            if (response.ok) newsletterForm.reset();
        } catch {
            status.textContent = "Couldn’t subscribe. Please try again.";
            status.setAttribute("data-error", "");
        } finally {
            submit.disabled = false;
        }
    });
}

const newsletter = document.querySelector(".footer-newsletter");

if (newsletter && "IntersectionObserver" in window && matchMedia("(prefers-reduced-motion: no-preference)").matches) {
    const observer = new IntersectionObserver(([entry]) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add("is-visible");
        observer.disconnect();
    }, { threshold: 0.15 });
    observer.observe(newsletter);
}
