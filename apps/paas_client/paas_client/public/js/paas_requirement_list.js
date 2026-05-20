frappe.ui.form.on("PAAS Requirement List", {
    refresh(frm) {
        if (frm.doc.docstatus === 1) {
            frm.add_custom_button(__("Create Material Request"), () => {
                frappe.prompt(
                    [
                        {
                            fieldname: "target_warehouse",
                            fieldtype: "Link",
                            label: __("Target Warehouse"),
                            options: "Warehouse",
                            reqd: 1,
                        },
                    ],
                    (values) => {
                        frappe.call({
                            method: "paas_client.procurement.material_request.make_material_request",
                            args: {
                                requirement_list: frm.doc.name,
                                target_warehouse: values.target_warehouse,
                            },
                            freeze: true,
                            freeze_message: __("Creating Material Request"),
                            callback(r) {
                                if (!r.message) return;
                                const action = r.message.created ? __("created") : __("already exists");
                                frappe.show_alert({
                                    message: __("Material Request {0}: {1}", [action, r.message.name]),
                                    indicator: r.message.created ? "green" : "orange",
                                });
                                frappe.set_route("Form", "Material Request", r.message.name);
                            },
                        });
                    },
                    __("Create Material Request"),
                    __("Create")
                );
            }, __("PAAS"));
        }
    },
});

frappe.ui.form.on("PAAS Requirement List Item", {
    item_code(frm, cdt, cdn) {
        const row = locals[cdt][cdn];
        if (!row.item_code) return;

        frappe.call({
            method: "paas_client.procurement.intelligence.get_item_purchase_history",
            args: { item_code: row.item_code, company: frm.doc.company },
            callback(r) {
                const history = r.message || {};
                const last = history.last_purchase;
                if (!last) {
                    frappe.show_alert({ message: __("No purchase history for {0}", [row.item_code]), indicator: "gray" });
                    return;
                }

                frappe.show_alert({
                    message: __("Last purchase: {0} from {1} at {2} {3}", [
                        last.purchase_order,
                        last.supplier,
                        last.currency,
                        format_currency(last.unit_price, last.currency),
                    ]),
                    indicator: "blue",
                });
            },
        });
    },
});
