document.addEventListener("DOMContentLoaded", () => {
    const lookups = document.querySelectorAll("[data-party-lookup]");
    if (!lookups.length) return;

    const buildUrl = (template, id) => template.replace(/\/0\/?$/, `/${id}/`);

    const renderResult = (target, data) => {
        if (!target) return;
        const phone = data.phone ? ` - ${data.phone}` : "";
        const address = data.address ? ` - ${data.address}` : "";
        target.textContent = `#${data.id} - ${data.name}${phone}${address}`;
    };

    const renderError = (target, message) => {
        if (!target) return;
        target.textContent = message || "لم يتم العثور على بيانات بهذا الرقم.";
    };

    const fetchParty = async (container, id) => {
        const result = container.querySelector("[data-party-lookup-result]");
        const select = container.parentElement.querySelector(".party-lookup-select")
            || container.closest("form")?.querySelector(`#id_${container.dataset.partyType}`);
        if (!id) {
            renderError(result, "أدخل الرقم لجلب البيانات.");
            return;
        }

        try {
            const response = await fetch(buildUrl(container.dataset.partyLookupUrl, id), {
                headers: { "X-Requested-With": "XMLHttpRequest" },
            });
            if (!response.ok) {
                renderError(result, "لا يوجد طرف بهذا الرقم.");
                if (select) select.value = "";
                return;
            }
            const data = await response.json();
            renderResult(result, data);
            if (select) select.value = String(data.id);
        } catch (_error) {
            renderError(result, "تعذر جلب البيانات الآن.");
        }
    };

    lookups.forEach((container) => {
        const input = container.querySelector(".party-lookup-id");
        const select = container.parentElement.querySelector(".party-lookup-select")
            || container.closest("form")?.querySelector(`#id_${container.dataset.partyType}`);
        if (!input) return;

        input.addEventListener("change", () => fetchParty(container, input.value.trim()));
        input.addEventListener("blur", () => fetchParty(container, input.value.trim()));

        select?.addEventListener("change", () => {
            input.value = select.value;
            fetchParty(container, select.value);
        });

        if (input.value) {
            fetchParty(container, input.value.trim());
        }
    });
});
