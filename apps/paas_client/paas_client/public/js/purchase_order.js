frappe.ui.form.on("Purchase Order", {
    refresh(frm) {
        if (!frm.is_new()) {
            frm.add_custom_button(__("PAAS Timeline"), () => show_paas_timeline(frm), __("PAAS"));
            frm.add_custom_button(__("Item History"), () => show_item_history(frm), __("PAAS"));
        }
    },

    before_workflow_action(frm) {
        if (!["Approve", "Reject"].includes(frm.selected_workflow_action)) {
            return;
        }

        return new Promise((resolve, reject) => {
            frappe.prompt(
                [
                    {
                        fieldname: "reason",
                        fieldtype: "Small Text",
                        label: __("Decision Reason"),
                        reqd: 1,
                    },
                ],
                (values) => {
                    frm.set_value("paas_owner_decision_reason", `${frm.selected_workflow_action}: ${values.reason}`);
                    frm.save().then(resolve).catch(reject);
                },
                __("Owner Decision"),
                __("Continue")
            );
        });
    },
});

function show_paas_timeline(frm) {
    frappe.call({
        method: "paas_client.procurement.timeline.get_purchase_order_timeline",
        args: { purchase_order: frm.doc.name },
        freeze: true,
        callback(r) {
            if (!r.message) return;

            const events = r.message.events || [];
            const rows = events.map((event) => {
                const route = event.document_type && event.document_name
                    ? `/app/${frappe.router.slug(event.document_type)}/${encodeURIComponent(event.document_name)}`
                    : "#";
                return `
                    <tr>
                        <td>${frappe.datetime.str_to_user(event.date || "")}</td>
                        <td>${frappe.utils.escape_html(event.event_type || "")}</td>
                        <td><a href="${route}">${frappe.utils.escape_html(event.document_name || "")}</a></td>
                        <td>${frappe.utils.escape_html(String(event.status || ""))}</td>
                        <td>${frappe.utils.escape_html(event.summary || "")}</td>
                    </tr>
                `;
            }).join("");

            const html = `
                <div class="paas-timeline-summary">
                    <p><b>${__("Supplier")}:</b> ${frappe.utils.escape_html(r.message.supplier || "")}</p>
                    <p><b>${__("Vessel")}:</b> ${frappe.utils.escape_html(r.message.vessel || "")}</p>
                </div>
                <div class="table-responsive">
                    <table class="table table-bordered">
                        <thead>
                            <tr>
                                <th>${__("Date")}</th>
                                <th>${__("Event")}</th>
                                <th>${__("Document")}</th>
                                <th>${__("Status")}</th>
                                <th>${__("Summary")}</th>
                            </tr>
                        </thead>
                        <tbody>${rows || `<tr><td colspan="5">${__("No timeline events found")}</td></tr>`}</tbody>
                    </table>
                </div>
            `;

            const dialog = new frappe.ui.Dialog({
                title: __("PAAS PO Timeline"),
                size: "extra-large",
                fields: [{ fieldtype: "HTML", fieldname: "timeline_html", options: html }],
            });
            dialog.show();
        },
    });
}

function show_item_history(frm) {
    const item = (frm.doc.items || []).find((row) => row.item_code);
    if (!item) {
        frappe.msgprint(__("No item found in this Purchase Order."));
        return;
    }

    frappe.call({
        method: "paas_client.procurement.intelligence.get_item_purchase_history",
        args: { item_code: item.item_code, company: frm.doc.company },
        freeze: true,
        callback(r) {
            const history = r.message || {};
            const rows = (history.recent_purchases || []).map((row) => `
                <tr>
                    <td><a href="/app/purchase-order/${encodeURIComponent(row.purchase_order)}">${frappe.utils.escape_html(row.purchase_order || "")}</a></td>
                    <td>${frappe.datetime.str_to_user(row.transaction_date || "")}</td>
                    <td>${frappe.utils.escape_html(row.supplier || "")}</td>
                    <td>${frappe.utils.escape_html(row.currency || "")} ${format_currency(row.unit_price || 0, row.currency)}</td>
                    <td>${frappe.utils.escape_html(String(row.qty || ""))} ${frappe.utils.escape_html(row.uom || "")}</td>
                </tr>
            `).join("");

            const dialog = new frappe.ui.Dialog({
                title: __("Purchase History: {0}", [item.item_code]),
                size: "large",
                fields: [
                    {
                        fieldtype: "HTML",
                        fieldname: "history",
                        options: `
                            <div class="table-responsive">
                                <table class="table table-bordered">
                                    <thead>
                                        <tr><th>PO</th><th>Date</th><th>Supplier</th><th>Unit Price</th><th>Qty</th></tr>
                                    </thead>
                                    <tbody>${rows || `<tr><td colspan="5">${__("No purchase history found")}</td></tr>`}</tbody>
                                </table>
                            </div>
                        `,
                    },
                ],
            });
            dialog.show();
        },
    });
}
