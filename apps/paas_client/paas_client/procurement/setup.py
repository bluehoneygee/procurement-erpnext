import json

import frappe


PARENT_WORKSPACE = "Home"

STANDARD_WORKSPACES_TO_HIDE = [
    "Payables",
    "Receivables",
    "Financial Reports",
    "Selling",
    "Assets",
    "Manufacturing",
    "Quality",
    "Projects",
    "Support",
    "Website",
    "CRM",
    "Tools",
    "ERPNext Settings",
    "Integrations",
    "ERPNext Integrations",
    "Welcome Workspace",
    "Build",
    "PAAS Client",
]

STANDARD_WORKSPACES_TO_SHOW = [
    "Accounting",
    "Buying",
    "Stock",
    "Users",
]

STANDARD_WORKSPACE_VISIBLE_LINKS = {
    "Accounting": {
        "Company",
        "Chart of Accounts",
        "Accounts Settings",
        "Fiscal Year",
        "Currency",
    },
    "Buying": {
        "Supplier",
        "Supplier Group",
        "Contact",
        "Address",
    },
    "Stock": {
        "Item",
        "Item Group",
        "Warehouse",
        "Unit of Measure (UOM)",
        "Brand",
    },
    "Users": {
        "User",
        "Role",
        "Role Profile",
        "User Permissions",
    },
}

STANDARD_WORKSPACE_VISIBLE_CARDS = {
    "Accounting": {"Accounting Masters", "Multi Currency"},
    "Buying": {"Supplier"},
    "Stock": {"Items Catalogue", "Settings"},
    "Users": {"Users", "Permissions"},
}

STANDARD_WORKSPACE_SHORTCUTS = {
    "Accounting": [
        {"type": "DocType", "label": "Company", "link_to": "Company", "color": "Blue"},
        {"type": "DocType", "label": "Currency", "link_to": "Currency", "color": "Cyan"},
        {"type": "DocType", "label": "Fiscal Year", "link_to": "Fiscal Year", "color": "Gray"},
        {"type": "DocType", "label": "Chart of Accounts", "link_to": "Account", "color": "Green"},
    ],
    "Buying": [
        {"type": "DocType", "label": "Supplier", "link_to": "Supplier", "color": "Blue"},
        {"type": "DocType", "label": "Supplier Group", "link_to": "Supplier Group", "color": "Gray"},
        {"type": "DocType", "label": "Contact", "link_to": "Contact", "color": "Cyan"},
        {"type": "DocType", "label": "Address", "link_to": "Address", "color": "Green"},
    ],
    "Stock": [
        {"type": "DocType", "label": "Item", "link_to": "Item", "color": "Blue"},
        {"type": "DocType", "label": "Warehouse", "link_to": "Warehouse", "color": "Green"},
        {"type": "DocType", "label": "Unit of Measure (UOM)", "link_to": "UOM", "color": "Cyan"},
        {"type": "DocType", "label": "Item Group", "link_to": "Item Group", "color": "Gray"},
    ],
    "Users": [
        {"type": "DocType", "label": "User", "link_to": "User", "color": "Blue"},
        {"type": "DocType", "label": "User Permissions", "link_to": "User Permission", "color": "Green"},
        {"type": "DocType", "label": "Role", "link_to": "Role", "color": "Gray"},
        {"type": "DocType", "label": "Role Profile", "link_to": "Role Profile", "color": "Cyan"},
    ],
}

STANDARD_WORKSPACE_DASHBOARD = {
    "Accounting": {
        "number_cards": ["PAAS Companies", "PAAS Accounts", "PAAS Fiscal Years", "PAAS Currencies"],
        "charts": ["PAAS Company Currency Mix", "PAAS Account Root Type"],
    },
    "Buying": {
        "number_cards": ["PAAS Suppliers", "PAAS Supplier Groups", "PAAS Contacts", "PAAS Addresses"],
        "charts": ["PAAS Supplier Type Mix", "PAAS Supplier Group Mix"],
    },
    "Stock": {
        "number_cards": ["PAAS Items", "PAAS Item Groups", "PAAS Warehouses", "PAAS UOMs"],
        "charts": ["PAAS Item Disabled Status", "PAAS Warehouse Group Mix"],
    },
    "Users": {
        "number_cards": ["PAAS Users", "PAAS Roles", "PAAS Role Profiles", "PAAS User Permissions"],
        "charts": ["PAAS User Enabled Status", "PAAS User Type Mix"],
    },
}

PARENT_WORKSPACE_CONTENT = [
    {"id": "paas_parent_header", "type": "header", "data": {"text": '<span class="h4"><b>Home</b></span>', "col": 12}},
    {"id": "paas_sc_procurement", "type": "shortcut", "data": {"shortcut_name": "Procurement", "col": 3}},
    {"id": "paas_sc_warehouse", "type": "shortcut", "data": {"shortcut_name": "Warehouse", "col": 3}},
    {"id": "paas_sc_vessel_ops", "type": "shortcut", "data": {"shortcut_name": "Vessel Operations", "col": 3}},
    {"id": "paas_sc_finance", "type": "shortcut", "data": {"shortcut_name": "Finance", "col": 3}},
    {"id": "paas_sc_reports", "type": "shortcut", "data": {"shortcut_name": "Reports", "col": 3}},
    {"id": "paas_parent_procurement", "type": "card", "data": {"card_name": "Procurement", "col": 3}},
    {"id": "paas_parent_warehouse", "type": "card", "data": {"card_name": "Warehouse", "col": 3}},
    {"id": "paas_parent_vessel", "type": "card", "data": {"card_name": "Vessel Operations", "col": 3}},
    {"id": "paas_parent_finance", "type": "card", "data": {"card_name": "Finance", "col": 3}},
    {"id": "paas_parent_reports", "type": "card", "data": {"card_name": "Reports", "col": 3}},
]

NUMBER_CARDS = {
    "PAAS Requirement Lists": {"document_type": "PAAS Requirement List", "label": "Requirement Lists"},
    "PAAS Price Comparisons": {"document_type": "PAAS Price Comparison", "label": "Price Comparisons"},
    "PAAS Contract Prices": {"document_type": "PAAS Contract Price", "label": "Contract Prices"},
    "PAAS Approval Matrix": {"document_type": "PAAS Approval Matrix", "label": "Approval Matrix"},
    "PAAS Approval Audit": {"document_type": "PAAS Approval Audit", "label": "Approval Audit"},
    "PAAS Approval Delegations": {"document_type": "PAAS Approval Delegation", "label": "Approval Delegations"},
    "PAAS Purchase Orders": {"document_type": "Purchase Order", "label": "Purchase Orders"},
    "PAAS Purchase Receipts": {"document_type": "Purchase Receipt", "label": "Receive Items"},
    "PAAS Delivery Notes": {"document_type": "Delivery Note", "label": "Delivery Items"},
    "PAAS Purchase Invoices": {"document_type": "Purchase Invoice", "label": "Purchase Invoices"},
    "PAAS Ready for Finance Invoices": {
        "document_type": "Purchase Invoice",
        "label": "Ready for Finance",
        "filters_json": '[["Purchase Invoice","paas_finance_handoff_status","=","Ready for Finance"]]',
    },
    "PAAS Invoice Handoffs": {"document_type": "PAAS Invoice Handoff", "label": "Invoice Handoffs"},
    "PAAS Finance Rejections": {
        "document_type": "PAAS Invoice Handoff",
        "label": "Finance Rejections",
        "filters_json": '[["PAAS Invoice Handoff","status","=","Rejected by Finance"]]',
    },
    "PAAS Payment Entries": {"document_type": "Payment Entry", "label": "Payment Entries"},
    "PAAS Suppliers": {"document_type": "Supplier", "label": "Suppliers"},
    "PAAS Vessels": {"document_type": "PAAS Vessel", "label": "Vessels"},
    "PAAS Vessel Equipment": {"document_type": "PAAS Vessel Equipment", "label": "Vessel Equipment"},
    "PAAS Hour Meter Batches": {"document_type": "PAAS Hour Meter Batch", "label": "Hour Meter Batches"},
    "PAAS Warehouses": {"document_type": "Warehouse", "label": "Warehouses"},
    "PAAS Companies": {"document_type": "Company", "label": "Companies"},
    "PAAS Accounts": {"document_type": "Account", "label": "Accounts"},
    "PAAS Fiscal Years": {"document_type": "Fiscal Year", "label": "Fiscal Years"},
    "PAAS Currencies": {"document_type": "Currency", "label": "Currencies"},
    "PAAS Supplier Groups": {"document_type": "Supplier Group", "label": "Supplier Groups"},
    "PAAS Contacts": {"document_type": "Contact", "label": "Contacts"},
    "PAAS Addresses": {"document_type": "Address", "label": "Addresses"},
    "PAAS Items": {"document_type": "Item", "label": "Items"},
    "PAAS Item Groups": {"document_type": "Item Group", "label": "Item Groups"},
    "PAAS UOMs": {"document_type": "UOM", "label": "UOMs"},
    "PAAS Users": {"document_type": "User", "label": "Users"},
    "PAAS Roles": {"document_type": "Role", "label": "Roles"},
    "PAAS Role Profiles": {"document_type": "Role Profile", "label": "Role Profiles"},
    "PAAS User Permissions": {"document_type": "User Permission", "label": "User Permissions"},
}

DASHBOARD_CHARTS = {
    "PAAS Requirement List Status": {
        "document_type": "PAAS Requirement List",
        "group_by_based_on": "docstatus",
        "label": "Requirement List Status",
    },
    "PAAS Purchase Order Status": {
        "document_type": "Purchase Order",
        "group_by_based_on": "status",
        "label": "Purchase Order Status",
    },
    "PAAS Receive Item Status": {
        "document_type": "Purchase Receipt",
        "group_by_based_on": "status",
        "label": "Receive Item Status",
    },
    "PAAS Delivery Item Status": {
        "document_type": "Delivery Note",
        "group_by_based_on": "status",
        "label": "Delivery Item Status",
    },
    "PAAS Invoice Status": {
        "document_type": "Purchase Invoice",
        "group_by_based_on": "status",
        "label": "Invoice Status",
    },
    "PAAS Finance Handoff Status": {
        "document_type": "PAAS Invoice Handoff",
        "group_by_based_on": "status",
        "label": "Finance Handoff Status",
    },
    "PAAS Invoice Finance Status": {
        "document_type": "Purchase Invoice",
        "group_by_based_on": "paas_finance_handoff_status",
        "label": "Invoice Finance Status",
    },
    "PAAS Vessel Types": {
        "document_type": "PAAS Vessel",
        "group_by_based_on": "vessel_type",
        "label": "Vessel Types",
    },
    "PAAS Company Currency Mix": {
        "document_type": "Company",
        "group_by_based_on": "default_currency",
        "label": "Company Currency Mix",
    },
    "PAAS Account Root Type": {
        "document_type": "Account",
        "group_by_based_on": "root_type",
        "label": "Account Root Type",
    },
    "PAAS Supplier Type Mix": {
        "document_type": "Supplier",
        "group_by_based_on": "supplier_type",
        "label": "Supplier Type Mix",
    },
    "PAAS Supplier Group Mix": {
        "document_type": "Supplier",
        "group_by_based_on": "supplier_group",
        "label": "Supplier Group Mix",
    },
    "PAAS Item Disabled Status": {
        "document_type": "Item",
        "group_by_based_on": "disabled",
        "label": "Item Disabled Status",
    },
    "PAAS Warehouse Group Mix": {
        "document_type": "Warehouse",
        "group_by_based_on": "is_group",
        "label": "Warehouse Group Mix",
    },
    "PAAS User Enabled Status": {
        "document_type": "User",
        "group_by_based_on": "enabled",
        "label": "User Enabled Status",
    },
    "PAAS User Type Mix": {
        "document_type": "User",
        "group_by_based_on": "user_type",
        "label": "User Type Mix",
    },
}

CHILD_WORKSPACES = {
    "Procurement": {
        "sequence_id": 3,
        "icon": "buying",
        "number_cards": ["PAAS Requirement Lists", "PAAS Price Comparisons", "PAAS Contract Prices", "PAAS Purchase Orders"],
        "charts": ["PAAS Requirement List Status", "PAAS Purchase Order Status"],
        "content": [
            {"id": "paas_proc_header", "type": "header", "data": {"text": '<span class="h4"><b>Procurement</b></span>', "col": 12}},
            {"id": "paas_proc_rl", "type": "shortcut", "data": {"shortcut_name": "Requirement List", "col": 3}},
            {"id": "paas_proc_mr", "type": "shortcut", "data": {"shortcut_name": "Material Request / PR", "col": 3}},
            {"id": "paas_proc_pc", "type": "shortcut", "data": {"shortcut_name": "Price Comparison", "col": 3}},
            {"id": "paas_proc_cp", "type": "shortcut", "data": {"shortcut_name": "Contract Price", "col": 3}},
            {"id": "paas_proc_matrix", "type": "shortcut", "data": {"shortcut_name": "Approval Matrix", "col": 3}},
            {"id": "paas_proc_po", "type": "shortcut", "data": {"shortcut_name": "Purchase Order", "col": 3}},
            {"id": "paas_proc_batch", "type": "shortcut", "data": {"shortcut_name": "Batch Approval", "col": 3}},
            {"id": "paas_proc_shortcut_spacer", "type": "spacer", "data": {"col": 3}},
            {"id": "paas_proc_card", "type": "card", "data": {"card_name": "Procurement Documents", "col": 6}},
            {"id": "paas_proc_finance_card", "type": "card", "data": {"card_name": "Finance Handoff", "col": 6}},
        ],
        "links": [
            {"type": "Card Break", "label": "Procurement Documents"},
            {"type": "Link", "label": "Requirement List", "link_type": "DocType", "link_to": "PAAS Requirement List"},
            {"type": "Link", "label": "Material Request / PR", "link_type": "DocType", "link_to": "Material Request"},
            {"type": "Link", "label": "Price Comparison", "link_type": "DocType", "link_to": "PAAS Price Comparison"},
            {"type": "Link", "label": "Contract Price", "link_type": "DocType", "link_to": "PAAS Contract Price"},
            {"type": "Link", "label": "Approval Matrix", "link_type": "DocType", "link_to": "PAAS Approval Matrix"},
            {"type": "Link", "label": "Approval Delegation", "link_type": "DocType", "link_to": "PAAS Approval Delegation"},
            {"type": "Link", "label": "Approval Audit", "link_type": "DocType", "link_to": "PAAS Approval Audit"},
            {"type": "Link", "label": "Purchase Order", "link_type": "DocType", "link_to": "Purchase Order"},
            {"type": "Link", "label": "Batch Approval", "link_type": "Page", "link_to": "paas-batch-approval"},
            {"type": "Card Break", "label": "Finance Handoff"},
            {"type": "Link", "label": "Purchase Invoice", "link_type": "DocType", "link_to": "Purchase Invoice"},
            {"type": "Link", "label": "Invoice Handoff", "link_type": "DocType", "link_to": "PAAS Invoice Handoff"},
        ],
        "shortcuts": [
            {"type": "DocType", "label": "Requirement List", "link_to": "PAAS Requirement List", "color": "Blue"},
            {"type": "DocType", "label": "Material Request / PR", "link_to": "Material Request", "color": "Cyan"},
            {"type": "DocType", "label": "Price Comparison", "link_to": "PAAS Price Comparison", "color": "Yellow"},
            {"type": "DocType", "label": "Contract Price", "link_to": "PAAS Contract Price", "color": "Purple"},
            {"type": "DocType", "label": "Approval Matrix", "link_to": "PAAS Approval Matrix", "color": "Gray"},
            {"type": "DocType", "label": "Approval Delegation", "link_to": "PAAS Approval Delegation", "color": "Gray"},
            {"type": "DocType", "label": "Approval Audit", "link_to": "PAAS Approval Audit", "color": "Gray"},
            {"type": "DocType", "label": "Purchase Order", "link_to": "Purchase Order", "color": "Green"},
            {"type": "Page", "label": "Batch Approval", "link_to": "paas-batch-approval", "color": "Gray"},
        ],
    },
    "Warehouse Operations": {
        "sequence_id": 4,
        "icon": "stock",
        "number_cards": ["PAAS Purchase Receipts", "PAAS Delivery Notes", "PAAS Warehouses", "PAAS Requirement Lists"],
        "charts": ["PAAS Receive Item Status", "PAAS Delivery Item Status"],
        "content": [
            {"id": "paas_wh_header", "type": "header", "data": {"text": '<span class="h4"><b>Warehouse</b></span>', "col": 12}},
            {"id": "paas_wh_pr", "type": "shortcut", "data": {"shortcut_name": "Purchase Receipt / Receive Item", "col": 3}},
            {"id": "paas_wh_dn", "type": "shortcut", "data": {"shortcut_name": "Delivery Note / Delivery Item", "col": 3}},
            {"id": "paas_wh_wh", "type": "shortcut", "data": {"shortcut_name": "Warehouse", "col": 3}},
            {"id": "paas_wh_card", "type": "card", "data": {"card_name": "Warehouse Documents", "col": 6}},
        ],
        "links": [
            {"type": "Card Break", "label": "Warehouse Documents"},
            {"type": "Link", "label": "Purchase Receipt / Receive Item", "link_type": "DocType", "link_to": "Purchase Receipt"},
            {"type": "Link", "label": "Delivery Note / Delivery Item", "link_type": "DocType", "link_to": "Delivery Note"},
            {"type": "Link", "label": "Warehouse", "link_type": "DocType", "link_to": "Warehouse"},
        ],
        "shortcuts": [
            {"type": "DocType", "label": "Purchase Receipt / Receive Item", "link_to": "Purchase Receipt", "color": "Green"},
            {"type": "DocType", "label": "Delivery Note / Delivery Item", "link_to": "Delivery Note", "color": "Orange"},
            {"type": "DocType", "label": "Warehouse", "link_to": "Warehouse", "color": "Blue"},
        ],
    },
    "Vessel Operations": {
        "sequence_id": 5,
        "icon": "organization",
        "number_cards": ["PAAS Vessels", "PAAS Vessel Equipment", "PAAS Hour Meter Batches", "PAAS Requirement Lists"],
        "charts": ["PAAS Vessel Types", "PAAS Requirement List Status"],
        "content": [
            {"id": "paas_vessel_header", "type": "header", "data": {"text": '<span class="h4"><b>Vessel Operations</b></span>', "col": 12}},
            {"id": "paas_vessel_vessel", "type": "shortcut", "data": {"shortcut_name": "Vessel", "col": 3}},
            {"id": "paas_vessel_equipment", "type": "shortcut", "data": {"shortcut_name": "Vessel Equipment", "col": 3}},
            {"id": "paas_vessel_hour_meter", "type": "shortcut", "data": {"shortcut_name": "Hour Meter Batch", "col": 3}},
            {"id": "paas_vessel_card", "type": "card", "data": {"card_name": "Vessel Master Data", "col": 6}},
        ],
        "links": [
            {"type": "Card Break", "label": "Vessel Master Data"},
            {"type": "Link", "label": "Vessel", "link_type": "DocType", "link_to": "PAAS Vessel"},
            {"type": "Link", "label": "Vessel Equipment", "link_type": "DocType", "link_to": "PAAS Vessel Equipment"},
            {"type": "Link", "label": "Hour Meter Batch", "link_type": "DocType", "link_to": "PAAS Hour Meter Batch"},
        ],
        "shortcuts": [
            {"type": "DocType", "label": "Vessel", "link_to": "PAAS Vessel", "color": "Blue"},
            {"type": "DocType", "label": "Vessel Equipment", "link_to": "PAAS Vessel Equipment", "color": "Cyan"},
            {"type": "DocType", "label": "Hour Meter Batch", "link_to": "PAAS Hour Meter Batch", "color": "Green"},
        ],
    },
    "Reports": {
        "sequence_id": 7,
        "icon": "chart",
        "number_cards": ["PAAS Requirement Lists", "PAAS Purchase Orders", "PAAS Purchase Receipts", "PAAS Purchase Invoices"],
        "charts": ["PAAS Requirement List Status", "PAAS Purchase Order Status"],
        "content": [
            {"id": "paas_reports_header", "type": "header", "data": {"text": '<span class="h4"><b>Reports</b></span>', "col": 12}},
            {"id": "paas_reports_card_proc", "type": "card", "data": {"card_name": "Procurement Reports", "col": 6}},
            {"id": "paas_reports_card_wh", "type": "card", "data": {"card_name": "Warehouse Reports", "col": 6}},
        ],
        "links": [
            {"type": "Card Break", "label": "Procurement Reports"},
            {"type": "Link", "label": "PAAS RL Detailed", "link_type": "Report", "link_to": "PAAS RL Detailed", "is_query_report": 1},
            {"type": "Link", "label": "PAAS PR Detailed", "link_type": "Report", "link_to": "PAAS PR Detailed", "is_query_report": 1},
            {"type": "Link", "label": "PAAS PO Detailed", "link_type": "Report", "link_to": "PAAS PO Detailed", "is_query_report": 1},
            {"type": "Link", "label": "PAAS RI Detailed", "link_type": "Report", "link_to": "PAAS RI Detailed", "is_query_report": 1},
            {"type": "Link", "label": "PAAS DI Detailed", "link_type": "Report", "link_to": "PAAS DI Detailed", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Purchase Invoice", "link_type": "Report", "link_to": "PAAS Purchase Invoice", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Invoice Handoff", "link_type": "Report", "link_to": "PAAS Invoice Handoff", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Procurement KPI", "link_type": "Report", "link_to": "PAAS Procurement KPI", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Approval Audit", "link_type": "Report", "link_to": "PAAS Approval Audit", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Price Comparison", "link_type": "Report", "link_to": "PAAS Price Comparison", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Contract Price", "link_type": "Report", "link_to": "PAAS Contract Price", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Manual Vendor Offer", "link_type": "Report", "link_to": "PAAS Manual Vendor Offer", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Contract vs Manual Price", "link_type": "Report", "link_to": "PAAS Contract vs Manual Price", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Double Procurement Warning", "link_type": "Report", "link_to": "PAAS Double Procurement Warning", "is_query_report": 1},
            {"type": "Card Break", "label": "Warehouse Reports"},
            {"type": "Link", "label": "PAAS Warehouse Item List", "link_type": "Report", "link_to": "PAAS Warehouse Item List", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Warehouse Mutation Report", "link_type": "Report", "link_to": "PAAS Warehouse Mutation Report", "is_query_report": 1},
        ],
        "shortcuts": [
            {"type": "Report", "label": "PAAS RL Detailed", "link_to": "PAAS RL Detailed", "color": "Blue"},
            {"type": "Report", "label": "PAAS PO Detailed", "link_to": "PAAS PO Detailed", "color": "Green"},
            {"type": "Report", "label": "PAAS Price Comparison", "link_to": "PAAS Price Comparison", "color": "Yellow"},
            {"type": "Report", "label": "PAAS Contract Price", "link_to": "PAAS Contract Price", "color": "Purple"},
            {"type": "Report", "label": "PAAS Warehouse Item List", "link_to": "PAAS Warehouse Item List", "color": "Cyan"},
            {"type": "Report", "label": "PAAS Warehouse Mutation Report", "link_to": "PAAS Warehouse Mutation Report", "color": "Orange"},
        ],
    },
    "Finance": {
        "sequence_id": 6,
        "icon": "accounting",
        "number_cards": [
            "PAAS Purchase Invoices",
            "PAAS Ready for Finance Invoices",
            "PAAS Invoice Handoffs",
            "PAAS Finance Rejections",
        ],
        "charts": ["PAAS Invoice Finance Status", "PAAS Finance Handoff Status"],
        "content": [
            {"id": "paas_finance_header", "type": "header", "data": {"text": '<span class="h4"><b>Finance</b></span>', "col": 12}},
            {"id": "paas_finance_pi", "type": "shortcut", "data": {"shortcut_name": "Purchase Invoice", "col": 3}},
            {"id": "paas_finance_handoff", "type": "shortcut", "data": {"shortcut_name": "Invoice Handoff", "col": 3}},
            {"id": "paas_finance_payment", "type": "shortcut", "data": {"shortcut_name": "Payment Entry", "col": 3}},
            {"id": "paas_finance_supplier", "type": "shortcut", "data": {"shortcut_name": "Supplier", "col": 3}},
            {"id": "paas_finance_card_handoff", "type": "card", "data": {"card_name": "Finance Handoff", "col": 6}},
            {"id": "paas_finance_card_accounting", "type": "card", "data": {"card_name": "Accounting Documents", "col": 6}},
            {"id": "paas_finance_card_reports", "type": "card", "data": {"card_name": "Finance Reports", "col": 6}},
        ],
        "links": [
            {"type": "Card Break", "label": "Finance Handoff"},
            {"type": "Link", "label": "Purchase Invoice", "link_type": "DocType", "link_to": "Purchase Invoice"},
            {"type": "Link", "label": "Invoice Handoff", "link_type": "DocType", "link_to": "PAAS Invoice Handoff"},
            {"type": "Card Break", "label": "Accounting Documents"},
            {"type": "Link", "label": "Payment Entry", "link_type": "DocType", "link_to": "Payment Entry"},
            {"type": "Link", "label": "Supplier", "link_type": "DocType", "link_to": "Supplier"},
            {"type": "Link", "label": "Journal Entry", "link_type": "DocType", "link_to": "Journal Entry"},
            {"type": "Card Break", "label": "Finance Reports"},
            {"type": "Link", "label": "PAAS Purchase Invoice", "link_type": "Report", "link_to": "PAAS Purchase Invoice", "is_query_report": 1},
            {"type": "Link", "label": "PAAS Invoice Handoff", "link_type": "Report", "link_to": "PAAS Invoice Handoff", "is_query_report": 1},
            {"type": "Link", "label": "Accounts Payable", "link_type": "Report", "link_to": "Accounts Payable", "is_query_report": 1},
            {"type": "Link", "label": "General Ledger", "link_type": "Report", "link_to": "General Ledger", "is_query_report": 1},
        ],
        "shortcuts": [
            {"type": "DocType", "label": "Purchase Invoice", "link_to": "Purchase Invoice", "color": "Green"},
            {"type": "DocType", "label": "Invoice Handoff", "link_to": "PAAS Invoice Handoff", "color": "Cyan"},
            {"type": "DocType", "label": "Payment Entry", "link_to": "Payment Entry", "color": "Blue"},
            {"type": "DocType", "label": "Supplier", "link_to": "Supplier", "color": "Yellow"},
        ],
    },
}

OBSOLETE_WORKSPACES = [
    "PAAS Procurement Home",
    "PAAS Procurement Dashboard",
    "PAAS Procurement",
    "PAAS Requirement List Menu",
    "PAAS Price Comparison Menu",
    "PAAS Purchase Order Menu",
    "PAAS Invoice Handoff Menu",
    "PAAS Warehouse Home",
    "PAAS Warehouse Dashboard",
    "PAAS Warehouse",
    "PAAS Receive Item Menu",
    "PAAS Delivery Item Menu",
    "PAAS Vessel Home",
    "PAAS Vessel Dashboard",
    "PAAS Vessel Operations",
    "PAAS Vessel Master Menu",
    "PAAS Reports Home",
    "PAAS Reports Dashboard",
    "PAAS Finance",
    "PAAS Reports",
]


WORKFLOW_STATES = {
    "Draft": "Inverse",
    "Pending Approval": "Warning",
    "Management Level 1 Approved": "Info",
    "Management Level 2 Approved": "Info",
    "Approved": "Success",
    "Rejected": "Danger",
    "Cancelled": "Danger",
}

WORKFLOW_ACTIONS = ["Submit for Approval", "Approve", "Reject", "Revise"]


def after_migrate():
    sync_branding_settings()
    sync_workflow_masters()
    sync_default_approval_matrix()
    sync_requirement_list_workflow()
    sync_purchase_order_workflow()
    sync_procurement_notifications()
    sync_dashboard_assets()
    sync_workspace_links()
    sync_workspace_visibility()
    sync_standard_workspace_link_visibility()
    cleanup_sidebar_menu_workspaces()


def sync_branding_settings():
    app_logo = "/files/bn-logo.svg"

    if frappe.db.exists("DocType", "Navbar Settings"):
        frappe.db.set_single_value("Navbar Settings", "app_logo", app_logo)

    if frappe.db.exists("DocType", "Website Settings"):
        frappe.db.set_single_value("Website Settings", "app_logo", app_logo)

    frappe.clear_cache()


def sync_workflow_masters():
    for state, style in WORKFLOW_STATES.items():
        if not frappe.db.exists("Workflow State", state):
            doc = frappe.new_doc("Workflow State")
            doc.workflow_state_name = state
            doc.style = style
            doc.insert(ignore_permissions=True)

    for action in WORKFLOW_ACTIONS:
        if not frappe.db.exists("Workflow Action Master", action):
            doc = frappe.new_doc("Workflow Action Master")
            doc.workflow_action_name = action
            doc.insert(ignore_permissions=True)


def sync_default_approval_matrix():
    defaults = [
        {
            "document_type": "Purchase Order",
            "currency": "IDR",
            "threshold_amount": 0,
            "approval_level": "Management Level 1",
            "approver_role": "Purchase Manager",
        },
        {
            "document_type": "Purchase Order",
            "currency": "IDR",
            "threshold_amount": 2000000,
            "approval_level": "Management Level 3",
            "approver_role": "Purchase Manager",
        },
    ]

    for row in defaults:
        if frappe.db.exists(
            "PAAS Approval Matrix",
            {
                "document_type": row["document_type"],
                "currency": row["currency"],
                "threshold_amount": row["threshold_amount"],
                "approval_level": row["approval_level"],
            },
        ):
            continue

        doc = frappe.new_doc("PAAS Approval Matrix")
        doc.update(row)
        doc.is_active = 1
        doc.insert(ignore_permissions=True)


def sync_requirement_list_workflow():
    _upsert_workflow(
        workflow_name="PAAS Requirement List Approval",
        document_type="PAAS Requirement List",
        states=[
            {"state": "Draft", "doc_status": "0", "allow_edit": "Stock User"},
            {"state": "Pending Approval", "doc_status": "0", "allow_edit": "Stock Manager"},
            {"state": "Approved", "doc_status": "1", "allow_edit": "Stock Manager"},
            {"state": "Rejected", "doc_status": "0", "allow_edit": "Stock Manager"},
        ],
        transitions=[
            {"state": "Draft", "action": "Submit for Approval", "next_state": "Pending Approval", "allowed": "Stock User"},
            {"state": "Pending Approval", "action": "Approve", "next_state": "Approved", "allowed": "Stock Manager"},
            {"state": "Pending Approval", "action": "Reject", "next_state": "Rejected", "allowed": "Stock Manager"},
            {"state": "Rejected", "action": "Revise", "next_state": "Draft", "allowed": "Stock User"},
        ],
    )


def sync_purchase_order_workflow():
    _upsert_workflow(
        workflow_name="PAAS Purchase Order Approval",
        document_type="Purchase Order",
        states=[
            {"state": "Draft", "doc_status": "0", "allow_edit": "Purchase User"},
            {"state": "Pending Approval", "doc_status": "0", "allow_edit": "Purchase Manager"},
            {"state": "Management Level 1 Approved", "doc_status": "0", "allow_edit": "Purchase Manager"},
            {"state": "Management Level 2 Approved", "doc_status": "0", "allow_edit": "Purchase Manager"},
            {"state": "Approved", "doc_status": "1", "allow_edit": "Purchase Manager"},
            {"state": "Rejected", "doc_status": "0", "allow_edit": "Purchase Manager"},
        ],
        transitions=[
            {"state": "Draft", "action": "Submit for Approval", "next_state": "Pending Approval", "allowed": "Purchase User"},
            {
                "state": "Pending Approval",
                "action": "Approve",
                "next_state": "Approved",
                "allowed": "Purchase Manager",
                "condition": 'doc.paas_approval_level_required == "Management Level 1"',
            },
            {
                "state": "Pending Approval",
                "action": "Approve",
                "next_state": "Management Level 1 Approved",
                "allowed": "Purchase Manager",
                "condition": 'doc.paas_approval_level_required in ["Management Level 2", "Management Level 3"]',
            },
            {
                "state": "Management Level 1 Approved",
                "action": "Approve",
                "next_state": "Approved",
                "allowed": "Purchase Manager",
                "condition": 'doc.paas_approval_level_required == "Management Level 2"',
            },
            {
                "state": "Management Level 1 Approved",
                "action": "Approve",
                "next_state": "Management Level 2 Approved",
                "allowed": "Purchase Manager",
                "condition": 'doc.paas_approval_level_required == "Management Level 3"',
            },
            {
                "state": "Management Level 2 Approved",
                "action": "Approve",
                "next_state": "Approved",
                "allowed": "Purchase Manager",
                "condition": 'doc.paas_approval_level_required == "Management Level 3"',
            },
            {"state": "Pending Approval", "action": "Reject", "next_state": "Rejected", "allowed": "Purchase Manager"},
            {"state": "Management Level 1 Approved", "action": "Reject", "next_state": "Rejected", "allowed": "Purchase Manager"},
            {"state": "Management Level 2 Approved", "action": "Reject", "next_state": "Rejected", "allowed": "Purchase Manager"},
            {"state": "Rejected", "action": "Revise", "next_state": "Draft", "allowed": "Purchase User"},
        ],
    )


def sync_procurement_notifications():
    notifications = [
        {
            "name": "PAAS Requirement List Pending Approval",
            "document_type": "PAAS Requirement List",
            "subject": "Requirement List {{ doc.name }} pending approval",
            "condition": 'doc.workflow_state == "Pending Approval"',
            "receiver_by_role": "Stock Manager",
            "message": "Requirement List {{ doc.name }} for {{ doc.company }} is pending approval.",
        },
        {
            "name": "PAAS Purchase Order Pending Approval",
            "document_type": "Purchase Order",
            "subject": "Purchase Order {{ doc.name }} pending approval",
            "condition": 'doc.workflow_state in ["Pending Approval", "Management Level 1 Approved", "Management Level 2 Approved"]',
            "receiver_by_role": "Purchase Manager",
            "message": "Purchase Order {{ doc.name }} for {{ doc.company }} requires approval. Total: {{ doc.get_formatted('grand_total') }}.",
        },
        {
            "name": "PAAS Invoice Ready for Finance",
            "document_type": "Purchase Invoice",
            "subject": "Purchase Invoice {{ doc.name }} ready for Finance",
            "condition": 'doc.paas_finance_handoff_status == "Ready for Finance"',
            "receiver_by_role": "Accounts User",
            "message": "Purchase Invoice {{ doc.name }} has been matched by Procurement and is ready for Finance handoff.",
        },
    ]

    for row in notifications:
        _upsert_notification(row)


def _upsert_notification(config):
    doc = frappe.get_doc("Notification", config["name"]) if frappe.db.exists("Notification", config["name"]) else frappe.new_doc("Notification")
    doc.name = config["name"]
    doc.flags.name_set = True
    doc.enabled = 1
    doc.is_standard = 0
    doc.channel = "System Notification"
    doc.subject = config["subject"]
    doc.event = "Value Change"
    doc.document_type = config["document_type"]
    doc.value_changed = "workflow_state" if config["document_type"] != "Purchase Invoice" else "paas_finance_handoff_status"
    doc.condition = config["condition"]
    doc.message_type = "Markdown"
    doc.message = config["message"]
    doc.set("recipients", [])
    doc.append("recipients", {"receiver_by_role": config["receiver_by_role"]})

    if doc.is_new():
        doc.insert(ignore_permissions=True)
    else:
        doc.save(ignore_permissions=True)


def _upsert_workflow(workflow_name, document_type, states, transitions):
    doc = frappe.get_doc("Workflow", workflow_name) if frappe.db.exists("Workflow", workflow_name) else frappe.new_doc("Workflow")
    doc.workflow_name = workflow_name
    doc.document_type = document_type
    doc.is_active = 1
    doc.override_status = 0
    doc.send_email_alert = 0
    doc.workflow_state_field = "workflow_state"
    doc.set("states", [])
    doc.set("transitions", [])

    for row in states:
        doc.append("states", row)

    for row in transitions:
        row = {**row, "allow_self_approval": 1}
        doc.append("transitions", row)

    if doc.is_new():
        doc.insert(ignore_permissions=True)
    else:
        doc.save(ignore_permissions=True)


def sync_dashboard_assets():
    for name, config in NUMBER_CARDS.items():
        _upsert_number_card(name, config)

    for name, config in DASHBOARD_CHARTS.items():
        _upsert_dashboard_chart(name, config)


def _upsert_number_card(name, config):
    doc = frappe.get_doc("Number Card", name) if frappe.db.exists("Number Card", name) else frappe.new_doc("Number Card")
    doc.name = name
    doc.flags.name_set = True
    doc.label = config["label"]
    doc.type = "Document Type"
    doc.document_type = config["document_type"]
    doc.function = "Count"
    doc.is_public = 1
    doc.module = "PAAS Client"
    doc.filters_json = config.get("filters_json", "[]")
    doc.show_full_number = 1

    if doc.is_new():
        doc.insert(ignore_permissions=True)
    else:
        doc.save(ignore_permissions=True)


def _upsert_dashboard_chart(name, config):
    doc = frappe.get_doc("Dashboard Chart", name) if frappe.db.exists("Dashboard Chart", name) else frappe.new_doc("Dashboard Chart")
    doc.name = name
    doc.flags.name_set = True
    doc.chart_name = name
    doc.module = "PAAS Client"
    doc.chart_type = "Group By"
    doc.document_type = config["document_type"]
    doc.group_by_type = "Count"
    doc.group_by_based_on = config["group_by_based_on"]
    doc.number_of_groups = 0
    doc.is_public = 1
    doc.type = config.get("type", "Donut")
    doc.filters_json = config.get("filters_json", "[]")
    doc.dynamic_filters_json = config.get("dynamic_filters_json", "[]")
    doc.custom_options = config.get("custom_options", '{"height": 280}')

    if doc.is_new():
        doc.insert(ignore_permissions=True)
    else:
        doc.save(ignore_permissions=True)


def sync_workspace_links():
    if not frappe.db.exists("Workspace", PARENT_WORKSPACE):
        return

    parent = frappe.get_doc("Workspace", PARENT_WORKSPACE)
    parent.parent_page = ""
    parent.sequence_id = 1
    parent.content = json.dumps(
        _build_workspace_content(
            PARENT_WORKSPACE_CONTENT,
            ["PAAS Requirement Lists", "PAAS Purchase Orders", "PAAS Vessels", "PAAS Purchase Invoices"],
            ["PAAS Requirement List Status"],
        )
    )
    _set_workspace_number_cards(
        parent,
        ["PAAS Requirement Lists", "PAAS Purchase Orders", "PAAS Vessels", "PAAS Purchase Invoices"],
    )
    _set_workspace_charts(parent, ["PAAS Requirement List Status"])
    _set_workspace_links(
        parent,
        [
            {"type": "Card Break", "label": "Procurement"},
            {"type": "Card Break", "label": "Warehouse"},
            {"type": "Card Break", "label": "Vessel Operations"},
            {"type": "Card Break", "label": "Finance"},
            {"type": "Card Break", "label": "Reports"},
        ],
    )
    _set_workspace_shortcuts(
        parent,
        [
            {"type": "URL", "label": "Procurement", "url": "/app/procurement", "color": "Blue"},
            {"type": "URL", "label": "Warehouse", "url": "/app/warehouse-operations", "color": "Green"},
            {"type": "URL", "label": "Vessel Operations", "url": "/app/vessel-operations", "color": "Cyan"},
            {"type": "URL", "label": "Finance", "url": "/app/finance", "color": "Purple"},
            {"type": "URL", "label": "Reports", "url": "/app/reports", "color": "Orange"},
        ],
    )
    parent.save(ignore_permissions=True)

    for title, config in CHILD_WORKSPACES.items():
        _upsert_workspace(title, config)

    for title in OBSOLETE_WORKSPACES:
        if frappe.db.exists("Workspace", title):
            frappe.delete_doc("Workspace", title, ignore_permissions=True, force=True)

    frappe.clear_cache()


def sync_workspace_visibility():
    for workspace_name in STANDARD_WORKSPACES_TO_HIDE:
        if frappe.db.exists("Workspace", workspace_name):
            frappe.db.set_value("Workspace", workspace_name, "is_hidden", 1)

    for workspace_name in [PARENT_WORKSPACE, *CHILD_WORKSPACES, *STANDARD_WORKSPACES_TO_SHOW]:
        if frappe.db.exists("Workspace", workspace_name):
            frappe.db.set_value("Workspace", workspace_name, "is_hidden", 0)

    frappe.clear_cache()


def sync_standard_workspace_link_visibility():
    for workspace_name, visible_links in STANDARD_WORKSPACE_VISIBLE_LINKS.items():
        if not frappe.db.exists("Workspace", workspace_name):
            continue

        workspace = frappe.get_doc("Workspace", workspace_name)
        visible_cards = STANDARD_WORKSPACE_VISIBLE_CARDS.get(workspace_name, set())
        changed = False

        for row in workspace.get("links", []):
            should_show = False
            if row.type == "Card Break":
                should_show = row.label in visible_cards
            else:
                should_show = row.label in visible_links or row.link_to in visible_links

            hidden = 0 if should_show else 1
            if row.hidden != hidden:
                row.hidden = hidden
                changed = True

        _set_workspace_shortcuts(workspace, STANDARD_WORKSPACE_SHORTCUTS.get(workspace_name, []))
        workspace.content = json.dumps(_build_standard_workspace_content(workspace_name))
        _set_workspace_number_cards(workspace, STANDARD_WORKSPACE_DASHBOARD.get(workspace_name, {}).get("number_cards", []))
        _set_workspace_charts(workspace, STANDARD_WORKSPACE_DASHBOARD.get(workspace_name, {}).get("charts", []))
        changed = True

        if changed:
            workspace.save(ignore_permissions=True)

    frappe.clear_cache()


def cleanup_sidebar_menu_workspaces():
    parent_titles = [*CHILD_WORKSPACES, *STANDARD_WORKSPACES_TO_SHOW]
    generated_workspaces = frappe.get_all(
        "Workspace",
        filters={"parent_page": ["in", parent_titles], "module": "PAAS Client"},
        pluck="name",
    )

    for workspace_name in generated_workspaces:
        doc = frappe.get_doc("Workspace", workspace_name)
        if doc.title.startswith(f"{doc.parent_page} - "):
            frappe.delete_doc("Workspace", workspace_name, ignore_permissions=True, force=True)

    frappe.clear_cache()


def _build_standard_workspace_content(workspace_name):
    dashboard_config = STANDARD_WORKSPACE_DASHBOARD.get(workspace_name, {})
    dashboard_content = _build_workspace_content(
        [],
        dashboard_config.get("number_cards", []),
        dashboard_config.get("charts", []),
    )

    content = [
        {
            "id": f"paas_std_{frappe.scrub(workspace_name)}_header",
            "type": "header",
            "data": {"text": f'<span class="h4"><b>{workspace_name}</b></span>', "col": 12},
        }
    ]

    shortcuts = STANDARD_WORKSPACE_SHORTCUTS.get(workspace_name, [])
    for index, row in enumerate(shortcuts):
        content.append(
            {
                "id": f"paas_std_{frappe.scrub(workspace_name)}_shortcut_{index}",
                "type": "shortcut",
                "data": {"shortcut_name": row["label"], "col": 3},
            }
        )

    cards = sorted(STANDARD_WORKSPACE_VISIBLE_CARDS.get(workspace_name, set()))
    if shortcuts and cards:
        content.append(
            {
                "id": f"paas_std_{frappe.scrub(workspace_name)}_spacer",
                "type": "spacer",
                "data": {"col": 12},
            }
        )

    for index, card_name in enumerate(cards):
        content.append(
            {
                "id": f"paas_std_{frappe.scrub(workspace_name)}_card_{index}",
                "type": "card",
                "data": {"card_name": card_name, "col": 6},
            }
        )

    return dashboard_content + content


def _upsert_workspace(title, config):
    workspace = frappe.get_doc("Workspace", title) if frappe.db.exists("Workspace", title) else frappe.new_doc("Workspace")
    workspace.label = config.get("label", title)
    workspace.title = config.get("label", title)
    workspace.module = "PAAS Client"
    workspace.parent_page = ""
    workspace.public = 1
    workspace.is_hidden = 0
    workspace.sequence_id = config["sequence_id"]
    workspace.icon = config.get("icon", "")
    workspace.content = json.dumps(
        _build_workspace_content(
            config["content"],
            config.get("number_cards", []),
            config.get("charts", []),
        )
    )
    _set_workspace_number_cards(workspace, config.get("number_cards", []))
    _set_workspace_charts(workspace, config.get("charts", []))
    _set_workspace_links(workspace, config["links"])
    _set_workspace_shortcuts(workspace, config.get("shortcuts", []))

    if workspace.is_new():
        workspace.insert(ignore_permissions=True)
    else:
        workspace.save(ignore_permissions=True)


def _build_workspace_content(content, number_cards, charts):
    dashboard_content = []

    for index, card_name in enumerate(number_cards):
        card_label = NUMBER_CARDS.get(card_name, {}).get("label", card_name)
        dashboard_content.append(
            {
                "id": f"paas_nc_{index}_{frappe.scrub(card_name)}",
                "type": "number_card",
                "data": {"number_card_name": card_label, "col": 3},
            }
        )

    for index, chart_name in enumerate(charts):
        chart_label = DASHBOARD_CHARTS.get(chart_name, {}).get("label", chart_name)
        dashboard_content.append(
            {
                "id": f"paas_chart_{index}_{frappe.scrub(chart_name)}",
                "type": "chart",
                "data": {"chart_name": chart_label, "col": 6 if len(charts) > 1 else 12},
            }
        )

    if dashboard_content:
        dashboard_content.append({"id": "paas_dashboard_spacer", "type": "spacer", "data": {"col": 12}})

    return dashboard_content + content


def _set_workspace_number_cards(workspace, number_cards):
    workspace.set("number_cards", [])
    for card_name in number_cards:
        workspace.append(
            "number_cards",
            {
                "number_card_name": card_name,
                "label": NUMBER_CARDS.get(card_name, {}).get("label", card_name),
            },
        )


def _set_workspace_charts(workspace, charts):
    workspace.set("charts", [])
    for chart_name in charts:
        workspace.append(
            "charts",
            {
                "chart_name": chart_name,
                "label": DASHBOARD_CHARTS.get(chart_name, {}).get("label", chart_name),
            },
        )


def _set_workspace_links(workspace, links):
    workspace.set("links", [])
    link_count_by_card = _get_link_count_by_card(links)

    for row in links:
        workspace.append(
            "links",
            {
                "type": row["type"],
                "label": row["label"],
                "link_type": row.get("link_type", "DocType"),
                "link_to": row.get("link_to"),
                "is_query_report": row.get("is_query_report", 0),
                "onboard": row.get("onboard", 0),
                "hidden": row.get("hidden", 0),
                "link_count": link_count_by_card.get(row["label"], 0) if row["type"] == "Card Break" else 0,
            },
        )


def _get_link_count_by_card(links):
    counts = {}
    current_card = None

    for row in links:
        if row["type"] == "Card Break":
            current_card = row["label"]
            counts[current_card] = 0
            continue

        if current_card:
            counts[current_card] += 1

    return counts


def _set_workspace_shortcuts(workspace, shortcuts):
    workspace.set("shortcuts", [])
    for row in shortcuts:
        shortcut = {
            "type": row["type"],
            "label": row["label"],
            "color": row.get("color"),
            "format": "{}",
        }
        if row["type"] == "URL":
            shortcut["url"] = row["url"]
        else:
            shortcut["link_to"] = row["link_to"]

        if row["type"] == "DocType":
            shortcut["doc_view"] = "List"

        workspace.append("shortcuts", shortcut)
