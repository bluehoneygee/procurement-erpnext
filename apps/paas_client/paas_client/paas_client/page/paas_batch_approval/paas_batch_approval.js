frappe.pages["paas-batch-approval"].on_page_load = function(wrapper) {
    const page = frappe.ui.make_app_page({
        parent: wrapper,
        title: __("PAAS Batch Approval"),
        single_column: true,
    });

    const state = { rows: [] };
    const $body = $(wrapper).find(".layout-main-section");

    page.set_primary_action(__("Refresh"), () => load_pending_approvals(), "refresh");
    page.add_inner_button(__("Approve Selected"), () => apply_action("Approve"));
    page.add_inner_button(__("Reject Selected"), () => apply_action("Reject"));

    $body.html(`
        <div class="paas-batch-approval">
            <p class="text-muted">${__("Select pending workflow actions, then approve or reject them with one shared reason.")}</p>
            <div class="paas-batch-table"></div>
        </div>
    `);

    load_pending_approvals();

    function load_pending_approvals() {
        frappe.call({
            method: "paas_client.procurement.approval.get_pending_approvals",
            freeze: true,
            callback(r) {
                state.rows = r.message || [];
                render_table();
            },
        });
    }

    function render_table() {
        const rows = state.rows.map((row, index) => `
            <tr>
                <td><input type="checkbox" class="paas-select" data-index="${index}"></td>
                <td>${frappe.utils.escape_html(row.reference_doctype || "")}</td>
                <td><a href="/app/${frappe.router.slug(row.reference_doctype)}/${encodeURIComponent(row.reference_name)}">${frappe.utils.escape_html(row.reference_name || "")}</a></td>
                <td>${frappe.utils.escape_html(row.workflow_state || "")}</td>
                <td>${frappe.datetime.str_to_user(row.creation || "")}</td>
                <td>${frappe.utils.escape_html(row.user || "")}</td>
            </tr>
        `).join("");

        $body.find(".paas-batch-table").html(`
            <div class="table-responsive">
                <table class="table table-bordered">
                    <thead>
                        <tr>
                            <th style="width: 40px"></th>
                            <th>${__("DocType")}</th>
                            <th>${__("Document")}</th>
                            <th>${__("Current State")}</th>
                            <th>${__("Requested At")}</th>
                            <th>${__("Assigned User")}</th>
                        </tr>
                    </thead>
                    <tbody>${rows || `<tr><td colspan="6">${__("No pending approvals found")}</td></tr>`}</tbody>
                </table>
            </div>
        `);
    }

    function selected_documents() {
        const selected = [];
        $body.find(".paas-select:checked").each(function() {
            const row = state.rows[$(this).data("index")];
            if (row) {
                selected.push({ doctype: row.reference_doctype, name: row.reference_name });
            }
        });
        return selected;
    }

    function apply_action(action) {
        const documents = selected_documents();
        if (!documents.length) {
            frappe.msgprint(__("Select at least one document."));
            return;
        }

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
                frappe.call({
                    method: "paas_client.procurement.approval.batch_apply_workflow",
                    args: { documents, action, reason: values.reason },
                    freeze: true,
                    freeze_message: __("Applying workflow action"),
                    callback() {
                        frappe.show_alert({ message: __("{0} applied", [action]), indicator: "green" });
                        load_pending_approvals();
                    },
                });
            },
            __("{0} Selected Documents", [action]),
            action
        );
    }
};
