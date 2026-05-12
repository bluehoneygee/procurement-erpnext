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
