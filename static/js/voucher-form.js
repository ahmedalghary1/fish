document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("voucherForm");
    if (!form) return;

    const partyTypeField = form.querySelector("#id_party_type");
    const voucherTypeField = form.querySelector("#id_voucher_type");
    const partyFields = form.querySelectorAll(".party-field");
    const receiptOption = voucherTypeField?.querySelector('option[value="receipt"]');

    const syncPartyFields = () => {
        const selectedParty = partyTypeField.value;
        partyFields.forEach((container) => {
            const fieldType = container.dataset.partyField;
            const isVisible = fieldType === selectedParty;
            container.style.display = isVisible ? "flex" : "none";
            container.querySelectorAll("select, input").forEach((field) => {
                field.disabled = !isVisible;
                if (!isVisible) field.value = "";
            });
        });

        if (selectedParty === "expense") {
            voucherTypeField.value = "payment";
            if (receiptOption) {
                receiptOption.disabled = true;
            }
        } else if (receiptOption) {
            receiptOption.disabled = false;
        }
    };

    partyTypeField.addEventListener("change", syncPartyFields);
    voucherTypeField?.addEventListener("change", syncPartyFields);
    syncPartyFields();
});
