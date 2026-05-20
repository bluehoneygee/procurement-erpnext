import time

import frappe
from frappe.tests.utils import FrappeTestCase

from paas_client.procurement.access import set_user_company_permission


def _delete_if_exists(doctype: str, name: str) -> None:
    for _ in range(3):
        try:
            if frappe.db.exists(doctype, name):
                frappe.delete_doc(doctype, name, force=True, ignore_permissions=True)
            return
        except (frappe.QueryTimeoutError, frappe.ValidationError):
            time.sleep(0.2)
    if frappe.db.exists(doctype, name):
        frappe.delete_doc(doctype, name, force=True, ignore_permissions=True)


def _ensure_company() -> str:
    company = "PT PAS Test"
    if not frappe.db.exists("Company", company):
        doc = frappe.get_doc(
            {
                "doctype": "Company",
                "company_name": company,
                "abbr": "PAST",
                "default_currency": "IDR",
                "country": "Indonesia",
            }
        )
        doc.insert(ignore_permissions=True)
    return company


def _ensure_company_named(company: str, abbr: str) -> str:
    if not frappe.db.exists("Company", company):
        frappe.get_doc(
            {
                "doctype": "Company",
                "company_name": company,
                "abbr": abbr,
                "default_currency": "IDR",
                "country": "Indonesia",
            }
        ).insert(ignore_permissions=True)
    return company


def _ensure_department(company: str) -> str:
    existing = frappe.db.get_value(
        "Department",
        {"department_name": "Technical Test", "company": company},
        "name",
    )
    if existing:
        return existing

    doc = frappe.get_doc(
        {
            "doctype": "Department",
            "department_name": "Technical Test",
            "company": company,
        }
    )
    doc.insert(ignore_permissions=True)
    return doc.name


def _ensure_uom() -> str:
    if not frappe.db.exists("UOM", {"uom_name": "PCS"}):
        frappe.get_doc({"doctype": "UOM", "uom_name": "PCS"}).insert(ignore_permissions=True)
    return "PCS"


def _ensure_item(uom: str) -> str:
    item = "PAAS-FILTER-OIL-ME"
    if not frappe.db.exists("Item", item):
        frappe.get_doc(
            {
                "doctype": "Item",
                "item_code": item,
                "item_name": "PAAS Oil Filter Main Engine",
                "item_group": "All Item Groups",
                "stock_uom": uom,
                "is_stock_item": 1,
            }
        ).insert(ignore_permissions=True)
    return item


def _ensure_warehouse(company: str) -> str:
    warehouse_name = "PAAS Smoke Warehouse"
    existing = frappe.db.get_value(
        "Warehouse",
        {"warehouse_name": warehouse_name, "company": company},
        "name",
    )
    if existing:
        return existing

    doc = frappe.get_doc(
        {
            "doctype": "Warehouse",
            "warehouse_name": warehouse_name,
            "company": company,
            "is_group": 0,
        }
    )
    try:
        doc.insert(ignore_permissions=True)
        return doc.name
    except frappe.DuplicateEntryError:
        fallback = frappe.db.get_value(
            "Warehouse",
            {"warehouse_name": warehouse_name, "company": company},
            "name",
        )
        if fallback:
            return fallback
        raise


def _ensure_supplier() -> str:
    supplier = "PT Alpha Marine Parts Test"
    if not frappe.db.exists("Supplier", supplier):
        frappe.get_doc(
            {
                "doctype": "Supplier",
                "supplier_name": supplier,
                "supplier_type": "Company",
                "paas_vendor_approval_status": "Approved",
                "paas_vendor_approval_reason": "Approved for PAAS smoke test.",
            }
        ).insert(ignore_permissions=True)
    return supplier


def _ensure_requester_user(company: str) -> str:
    user = "requester.pas@example.com"

    if not frappe.db.exists("User", user):
        frappe.get_doc(
            {
                "doctype": "User",
                "email": user,
                "first_name": "PAS",
                "last_name": "Requester",
                "send_welcome_email": 0,
                "roles": [
                    {"role": "Purchase User"},
                    {"role": "Stock User"},
                ],
            }
        ).insert(ignore_permissions=True)

    for _ in range(3):
        try:
            user_doc = frappe.get_doc("User", user)
            existing_roles = {row.role for row in user_doc.roles}
            for role in ("Purchase User", "Stock User"):
                if role not in existing_roles:
                    user_doc.append("roles", {"role": role})
            user_doc.save(ignore_permissions=True)
            break
        except frappe.TimestampMismatchError:
            time.sleep(0.2)
    else:
        user_doc = frappe.get_doc("User", user)
        existing_roles = {row.role for row in user_doc.roles}
        for role in ("Purchase User", "Stock User"):
            if role not in existing_roles:
                user_doc.append("roles", {"role": role})
        user_doc.save(ignore_permissions=True)

    set_user_company_permission(user, company)
    return user


def run():
    company = _ensure_company()
    department = _ensure_department(company)
    uom = _ensure_uom()
    item = _ensure_item(uom)
    supplier = _ensure_supplier()

    for doctype, name in (
        ("PAAS Price Comparison", "PC-SMOKE-001"),
        ("PAAS Requirement List", "RL-SMOKE-001"),
        ("PAAS Hour Meter Batch", "HMB-SMOKE-001"),
        ("PAAS Vessel Equipment", "EQ-SMOKE-ME-PORT"),
        ("PAAS Vessel", "TB-SMOKE-001"),
    ):
        _delete_if_exists(doctype, name)

    vessel = frappe.get_doc(
        {
            "doctype": "PAAS Vessel",
            "vessel_code": "TB-SMOKE-001",
            "vessel_name": "Smoke Tugboat",
            "company": company,
            "vessel_type": "Tugboat",
            "status": "Active",
        }
    )
    vessel.insert(ignore_permissions=True)

    equipment = frappe.get_doc(
        {
            "doctype": "PAAS Vessel Equipment",
            "vessel": vessel.name,
            "equipment_name": "Main Engine Port",
            "equipment_type": "Main Engine",
            "side": "Port",
            "legacy_side_label": "kiri",
            "brand": "MITSUBISHI",
            "model_type": "S6R2-MPTK2",
            "serial_number": "SMOKE-ME-001",
            "hour_meter_tracked": 1,
            "current_hour_meter": 100,
            "is_active": 1,
        }
    )
    equipment.insert(ignore_permissions=True)

    hour_meter = frappe.get_doc(
        {
            "doctype": "PAAS Hour Meter Batch",
            "vessel": vessel.name,
            "log_date": "2026-04-15",
            "log_time": "00:00:00",
            "note": "Smoke test",
            "logs": [
                {
                    "equipment": equipment.name,
                    "total_hour": 115,
                    "running_hour": 15,
                    "is_override": 0,
                    "reset_flag": 0,
                }
            ],
        }
    )
    hour_meter.insert(ignore_permissions=True)
    hour_meter.submit()

    updated_hour = frappe.db.get_value("PAAS Vessel Equipment", equipment.name, "current_hour_meter")
    if updated_hour != 115:
        frappe.throw(f"Expected equipment current_hour_meter=115, got {updated_hour}")

    requirement = frappe.get_doc(
        {
            "doctype": "PAAS Requirement List",
            "title": "Smoke Maintenance Request",
            "company": company,
            "vessel": vessel.name,
            "department": department,
            "rl_date": "2026-04-16",
            "rl_type": "Engine",
            "purpose": "Maintenance",
            "source_hour_meter_batch": hour_meter.name,
            "items": [
                {
                    "item_code": item,
                    "qty": 3,
                    "uom": uom,
                    "equipment_type": "Main Engine",
                    "side": "Both",
                    "is_engine_part": 1,
                    "notes": "Smoke item",
                }
            ],
        }
    )
    requirement.insert(ignore_permissions=True)

    comparison = frappe.get_doc(
        {
            "doctype": "PAAS Price Comparison",
            "requirement_list": requirement.name,
            "comparison_date": "2026-04-17",
            "prepared_by": "Administrator",
            "offers": [
                {
                    "item_code": item,
                    "supplier": supplier,
                    "currency": "IDR",
                    "qty": 3,
                    "unit_price": 475000,
                    "tax_amount": 0,
                    "other_cost": 0,
                    "effective_total": 1425000,
                    "lead_time_days": 2,
                    "is_selected": 1,
                    "selection_reason": "Smoke selected supplier",
                }
            ],
        }
    )
    comparison.insert(ignore_permissions=True)

    return {
        "company": company,
        "vessel": vessel.name,
        "equipment": equipment.name,
        "hour_meter_batch": hour_meter.name,
        "requirement_list": requirement.name,
        "price_comparison": comparison.name,
        "updated_hour_meter": updated_hour,
    }


def run_no_approval_checks():
    company = _ensure_company()
    uom = _ensure_uom()
    item = _ensure_item(uom)
    warehouse = _ensure_warehouse(company)
    supplier = _ensure_supplier()
    user = _ensure_requester_user(company)
    original_user = frappe.session.user

    blocked_error = None
    workflow_state = None
    po_name = None
    try:
        frappe.set_user(user)
        try:
            po = frappe.get_doc(
                {
                    "doctype": "Purchase Order",
                    "company": company,
                    "supplier": supplier,
                    "schedule_date": "2026-05-20",
                    "paas_vendor_release_status": "Released",
                    "items": [
                        {
                            "item_code": item,
                            "qty": 1,
                            "uom": uom,
                            "schedule_date": "2026-05-20",
                            "rate": 100000,
                            "warehouse": warehouse,
                        }
                    ],
                }
            )
            po.insert(ignore_permissions=True)
            po_name = po.name
            workflow_state = po.get("workflow_state")
        except Exception as exc:
            blocked_error = str(exc)
    finally:
        frappe.set_user(original_user)

    if not blocked_error:
        frappe.throw("Expected vendor release to be blocked before approval workflow.")

    if "cannot be released to vendor before approval is complete" not in blocked_error.lower():
        frappe.throw(f"Unexpected no-approval error message: {blocked_error}")

    return {
        "user": user,
        "purchase_order": po_name,
        "warehouse": warehouse,
        "workflow_state": workflow_state,
        "blocked_error": blocked_error,
    }


def run_negative_checks():
    company = _ensure_company()
    department = _ensure_department(company)
    uom = _ensure_uom()
    item = _ensure_item(uom)
    supplier = _ensure_supplier()

    errors = {}

    try:
        frappe.get_doc(
            {
                "doctype": "PAAS Vessel",
                "vessel_code": "BG-SMOKE-INVALID",
                "vessel_name": "Invalid Barge",
                "company": company,
                "vessel_type": "Barge",
                "status": "Active",
            }
        ).insert(ignore_permissions=True)
    except Exception as exc:
        errors["barge_requires_size_feet"] = str(exc)

    try:
        frappe.get_doc(
            {
                "doctype": "PAAS Requirement List",
                "title": "Invalid Engine Item",
                "company": company,
                "department": department,
                "rl_date": "2026-04-16",
                "rl_type": "Engine",
                "purpose": "Maintenance",
                "items": [
                    {
                        "item_code": item,
                        "qty": 1,
                        "uom": uom,
                        "equipment_type": "Main Engine",
                        "side": "None",
                        "is_engine_part": 1,
                    }
                ],
            }
        ).insert(ignore_permissions=True)
    except Exception as exc:
        errors["engine_part_requires_side"] = str(exc)

    requirement = frappe.get_doc(
        {
            "doctype": "PAAS Requirement List",
            "title": "Invalid Comparison Request",
            "company": company,
            "department": department,
            "rl_date": "2026-04-16",
            "rl_type": "Deck",
            "purpose": "General",
            "items": [{"item_code": item, "qty": 1, "uom": uom, "side": "None"}],
        }
    )
    requirement.insert(ignore_permissions=True)

    try:
        frappe.get_doc(
            {
                "doctype": "PAAS Price Comparison",
                "requirement_list": requirement.name,
                "comparison_date": "2026-04-17",
                "offers": [
                    {
                        "item_code": item,
                        "supplier": supplier,
                        "currency": "IDR",
                        "qty": 1,
                        "unit_price": 100000,
                        "effective_total": 100000,
                        "is_selected": 1,
                    },
                    {
                        "item_code": item,
                        "supplier": supplier,
                        "currency": "IDR",
                        "qty": 1,
                        "unit_price": 90000,
                        "effective_total": 90000,
                        "is_selected": 1,
                    },
                ],
            }
        ).insert(ignore_permissions=True)
    except Exception as exc:
        errors["one_selected_offer_per_item"] = str(exc)

    expected = {"barge_requires_size_feet", "engine_part_requires_side", "one_selected_offer_per_item"}
    missing = expected - set(errors)
    if missing:
        frappe.throw(f"Missing expected validation errors: {sorted(missing)}")

    return errors


def run_multi_company_checks():
    company_a = _ensure_company_named("PT PAS Access A", "PASA")
    company_b = _ensure_company_named("PT PAS Access B", "PASB")
    department = _ensure_department(company_a)
    uom = _ensure_uom()
    item = _ensure_item(uom)
    user = "paas.access.test@example.com"
    original_user = frappe.session.user

    if not frappe.db.exists("User", user):
        doc = frappe.get_doc(
            {
                "doctype": "User",
                "email": user,
                "first_name": "PAAS Access",
                "last_name": "Test",
                "send_welcome_email": 0,
                "roles": [
                    {"role": "Purchase User"},
                    {"role": "Stock User"},
                ],
            }
        )
        doc.insert(ignore_permissions=True)

    set_user_company_permission(user, company_a)

    allowed_name = None
    blocked_error = None
    report_error = None
    try:
        frappe.set_user(user)
        allowed = frappe.get_doc(
            {
                "doctype": "PAAS Requirement List",
                "title": "Allowed Company Request",
                "company": company_a,
                "department": department,
                "rl_date": "2026-05-14",
                "rl_type": "Engine",
                "purpose": "Maintenance",
                "items": [{"item_code": item, "qty": 1, "uom": uom, "side": "Both", "is_engine_part": 1}],
            }
        )
        allowed.insert(ignore_permissions=True)
        allowed_name = allowed.name

        try:
            blocked = frappe.get_doc(
                {
                    "doctype": "PAAS Requirement List",
                    "title": "Blocked Company Request",
                    "company": company_b,
                    "department": department,
                    "rl_date": "2026-05-14",
                    "rl_type": "Engine",
                    "purpose": "Maintenance",
                    "items": [{"item_code": item, "qty": 1, "uom": uom, "side": "Both", "is_engine_part": 1}],
                }
            )
            blocked.insert(ignore_permissions=True)
        except Exception as exc:
            blocked_error = str(exc)

        try:
            from paas_client.procurement.reports import rl_detailed

            rl_detailed({"company": company_b})
        except Exception as exc:
            report_error = str(exc)
    finally:
        frappe.set_user(original_user)

    if not blocked_error:
        frappe.throw("Expected blocked company validation error.")
    if not report_error:
        frappe.throw("Expected blocked company report validation error.")

    return {
        "user": user,
        "allowed_company": company_a,
        "blocked_company": company_b,
        "allowed_requirement_list": allowed_name,
        "blocked_error": blocked_error,
        "report_error": report_error,
    }


def run_report_export_checks():
    from paas_client.procurement import reports

    report_functions = {
        "PAAS RL Detailed": reports.rl_detailed,
        "PAAS PR Detailed": reports.pr_detailed,
        "PAAS PO Detailed": reports.po_detailed,
        "PAAS RI Detailed": reports.ri_detailed,
        "PAAS DI Detailed": reports.di_detailed,
        "PAAS Purchase Invoice": reports.purchase_invoice,
        "PAAS Invoice Handoff": reports.invoice_handoff,
        "PAAS Procurement KPI": reports.procurement_kpi,
        "PAAS Approval Audit": reports.approval_audit,
        "PAAS Price Comparison": reports.price_comparison,
        "PAAS Contract Price": reports.contract_price,
        "PAAS Manual Vendor Offer": reports.manual_vendor_offer,
        "PAAS Contract vs Manual Price": reports.contract_vs_manual_price,
        "PAAS Double Procurement Warning": reports.double_procurement_warning,
        "PAAS Warehouse Item List": reports.warehouse_item_list,
        "PAAS Warehouse Mutation Report": reports.warehouse_mutation_report,
    }
    checked = {}
    for report_name, execute in report_functions.items():
        if not frappe.db.exists("Report", report_name):
            frappe.throw(f"Missing report: {report_name}")
        report_type = frappe.db.get_value("Report", report_name, "report_type")
        if report_type != "Script Report":
            frappe.throw(f"Report {report_name} must be a Script Report.")
        columns, data = execute({})
        if not columns:
            frappe.throw(f"Report {report_name} returned no columns.")
        checked[report_name] = {"columns": len(columns), "rows": len(data)}

    return checked


class TestPAASProcurementSmoke(FrappeTestCase):
    def test_smoke_run(self):
        self.assertIn("price_comparison", run())

    def test_negative_checks(self):
        self.assertIn("engine_part_requires_side", run_negative_checks())

    def test_no_approval_checks(self):
        self.assertIn("blocked_error", run_no_approval_checks())

    def test_report_export_checks(self):
        self.assertIn("PAAS PO Detailed", run_report_export_checks())
