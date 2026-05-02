document.addEventListener("DOMContentLoaded", () => {
    const form = document.getElementById("invoiceForm");
    if (!form) return;

    const itemsData = JSON.parse(document.getElementById("itemsPayload").textContent);
    const itemsMap = Object.fromEntries(itemsData.map((item) => [String(item.id), item]));
    const prefix = form.dataset.formPrefix;
    const totalFormsInput = document.getElementById(`id_${prefix}-TOTAL_FORMS`);
    const itemsContainer = document.getElementById("invoiceItems");
    const template = document.getElementById("emptyInvoiceRow");
    const invoiceDiscountField = document.getElementById("id_discount");
    const cashPaidField = document.getElementById("id_cash_paid");

    const parseNumber = (value) => parseFloat(value || 0) || 0;
    const formatNumber = (value) => value.toFixed(2);
    const formatQuantity = (value) => value.toFixed(3);

    const getBakshaCount = (row) => {
        const qty = parseNumber(row.querySelector(".qty-field")?.value);
        const unit = row.querySelector(".unit-field")?.value;
        return unit === "baksha" ? qty : qty / 20;
    };

    const updateRowTotal = (row) => {
        const qty = parseNumber(row.querySelector(".qty-field")?.value);
        const price = parseNumber(row.querySelector(".price-field")?.value);
        const discount = parseNumber(row.querySelector(".line-discount-field")?.value);
        const commission = parseNumber(row.querySelector(".commission-field")?.value);
        const total = Math.max((qty * price) - discount, 0);
        const commissionTotal = Math.max(qty * commission, 0);
        const target = row.querySelector("[data-line-total]");
        if (target) target.textContent = formatNumber(total);
        const commissionTarget = row.querySelector("[data-line-commission]");
        if (commissionTarget) commissionTarget.textContent = formatNumber(commissionTotal);
        const bakshaCount = getBakshaCount(row);
        const bakshaTarget = row.querySelector("[data-line-baksha]");
        if (bakshaTarget) bakshaTarget.textContent = formatQuantity(bakshaCount);
        return { total, commissionTotal, bakshaCount };
    };

    const updateSummary = () => {
        let subtotal = 0;
        let totalCommission = 0;
        let totalBaksha = 0;
        itemsContainer.querySelectorAll("[data-form-row]").forEach((row) => {
            const deleteField = row.querySelector('input[type="checkbox"][name$="-DELETE"]');
            if (deleteField && deleteField.checked) return;
            const rowTotals = updateRowTotal(row);
            subtotal += rowTotals.total;
            totalCommission += rowTotals.commissionTotal;
            totalBaksha += rowTotals.bakshaCount;
        });

        const invoiceDiscount = parseNumber(invoiceDiscountField.value);
        const cashPaid = parseNumber(cashPaidField.value);
        const netTotal = Math.max(subtotal - invoiceDiscount, 0);
        const remaining = Math.max(netTotal - cashPaid, 0);

        document.getElementById("subtotalValue").textContent = formatNumber(subtotal);
        document.getElementById("bakshaValue").textContent = formatQuantity(totalBaksha);
        document.getElementById("commissionValue").textContent = formatNumber(totalCommission);
        document.getElementById("discountValue").textContent = formatNumber(invoiceDiscount);
        document.getElementById("netTotalValue").textContent = formatNumber(netTotal);
        document.getElementById("cashPaidValue").textContent = formatNumber(cashPaid);
        document.getElementById("remainingValue").textContent = formatNumber(remaining);
    };

    const attachRowEvents = (row) => {
        row.querySelectorAll(".item-field, .unit-field, .qty-field, .price-field, .line-discount-field, .commission-field").forEach((field) => {
            field.addEventListener("change", () => {
                if (field.classList.contains("item-field")) {
                    const item = itemsMap[field.value];
                    row.dataset.availableQty = item?.current_qty || "";
                    row.title = item ? `المتاح: ${item.display_quantity} ${item.quantity_unit}` : "";
                }
                updateSummary();
            });
            field.addEventListener("input", updateSummary);
        });

        const removeButton = row.querySelector(".remove-row");
        if (removeButton) {
            removeButton.addEventListener("click", () => {
                const deleteField = row.querySelector('input[type="checkbox"][name$="-DELETE"]');
                if (deleteField) {
                    deleteField.checked = true;
                    row.style.display = "none";
                } else {
                    row.remove();
                }
                updateSummary();
            });
        }
    };

    const addNewRow = () => {
        const index = parseInt(totalFormsInput.value, 10);
        const html = template.innerHTML.replaceAll("__prefix__", index);
        const wrapper = document.createElement("div");
        wrapper.innerHTML = html.trim();
        const row = wrapper.firstElementChild;
        itemsContainer.appendChild(row);
        totalFormsInput.value = index + 1;
        attachRowEvents(row);
        updateSummary();
    };

    document.querySelectorAll("[data-form-row]").forEach(attachRowEvents);

    invoiceDiscountField?.addEventListener("input", updateSummary);
    cashPaidField?.addEventListener("input", updateSummary);
    document.getElementById("addInvoiceRow")?.addEventListener("click", addNewRow);

    updateSummary();
});
