import frappe
from frappe import _


def get_user_default_company(user=None):
    user = user or frappe.session.user
    if not user or user == "Guest":
        return None

    return frappe.db.get_value("User", user, "paas_default_company")


def get_user_companies(user=None):
    user = user or frappe.session.user
    if not user or user == "Guest":
        return []

    if "System Manager" in frappe.get_roles(user):
        return []

    return frappe.db.get_all(
        "User Permission",
        filters={
            "user": user,
            "allow": "Company",
            "applicable_for": ["in", ["", None]],
            "hide_descendants": 0,
        },
        pluck="for_value",
    ) or frappe.db.get_all(
        "User Permission",
        filters={
            "user": user,
            "allow": "Company",
        },
        pluck="for_value",
    )


def set_default_company(doc):
    if doc.get("company"):
        return

    default_company = get_user_default_company()
    if default_company:
        doc.company = default_company


def validate_company_access(company, user=None):
    if not company:
        return

    allowed_companies = get_user_companies(user)
    if allowed_companies and company not in allowed_companies:
        frappe.throw(_("User is not permitted for company {0}.").format(company))


def validate_doc_company_access(doc):
    validate_company_access(doc.get("company"))


def company_query_condition(user=None, company_field="company"):
    allowed_companies = get_user_companies(user)
    if not allowed_companies:
        return ""

    escaped = ", ".join(frappe.db.escape(company) for company in allowed_companies)
    return f"`tab{{doctype}}`.`{company_field}` in ({escaped})"


def company_query_condition_for(doctype, user=None, company_field="company"):
    condition = company_query_condition(user, company_field)
    return condition.format(doctype=doctype) if condition else ""


def set_user_company_permission(user, company, is_default=True):
    if not frappe.db.exists("User", user):
        frappe.throw(_("User {0} does not exist.").format(user))
    if not frappe.db.exists("Company", company):
        frappe.throw(_("Company {0} does not exist.").format(company))

    if not frappe.db.exists("User Permission", {"user": user, "allow": "Company", "for_value": company}):
        doc = frappe.get_doc(
            {
                "doctype": "User Permission",
                "user": user,
                "allow": "Company",
                "for_value": company,
                "apply_to_all_doctypes": 1,
            }
        )
        doc.insert(ignore_permissions=True)

    if is_default:
        frappe.db.set_value("User", user, "paas_default_company", company)

    return {"user": user, "company": company, "is_default": is_default}
