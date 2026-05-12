frappe.ui.form.on("Purchase Order", {
    refresh(frm) {
        if (!frm.is_new()) {
            frm.add_custom_button(__("PAAS Timeline"), () => show_paas_timeline(frm), __("PAAS"));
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
