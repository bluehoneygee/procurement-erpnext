import frappe
from frappe.utils.password import update_password

from paas_client.procurement.access import set_user_company_permission


MINIMAL_COMPANIES = [
    {
        "company_name": "PT PAS Test",
        "abbr": "PAST",
        "default_currency": "IDR",
        "country": "Indonesia",
    },
    {
        "company_name": "PT PAS Access B",
        "abbr": "PASB",
        "default_currency": "IDR",
        "country": "Indonesia",
    },
]

MINIMAL_USERS = [
    {
        "email": "requester.pas@example.com",
        "first_name": "PAS",
        "last_name": "Requester",
        "roles": ["Stock User", "Purchase User"],
        "company": "PT PAS Test",
    },
    {
        "email": "approver.pas@example.com",
        "first_name": "PAS",
        "last_name": "Approver",
        "roles": ["Stock Manager", "Purchase Manager"],
        "company": "PT PAS Test",
    },
    {
        "email": "finance.pas@example.com",
        "first_name": "PAS",
        "last_name": "Finance",
        "roles": ["Accounts User"],
        "company": "PT PAS Test",
    },
]


def seed_minimal_user_permissions(password="Passw0rd!"):
    """Create minimal PAAS manual testing companies, users, roles, and company permissions."""
    companies = [_ensure_company(row) for row in MINIMAL_COMPANIES]
    users = [_ensure_user(row, password) for row in MINIMAL_USERS]

    frappe.db.commit()

    return {
        "companies": companies,
        "users": users,
        "password": password,
        "note": "PT PAS Access B intentionally has no user permission for negative multi-company testing.",
    }


def _ensure_company(row):
    company_name = row["company_name"]
    if not frappe.db.exists("Company", company_name):
        frappe.get_doc({"doctype": "Company", **row}).insert(ignore_permissions=True)

    return company_name


def _ensure_user(row, password):
    email = row["email"]
    if frappe.db.exists("User", email):
        user = frappe.get_doc("User", email)
        user.enabled = 1
        user.first_name = row["first_name"]
        user.last_name = row["last_name"]
    else:
        user = frappe.get_doc(
            {
                "doctype": "User",
                "email": email,
                "first_name": row["first_name"],
                "last_name": row["last_name"],
                "enabled": 1,
                "send_welcome_email": 0,
                "user_type": "System User",
            }
        )
        user.insert(ignore_permissions=True)

    user.save(ignore_permissions=True)
    _ensure_roles(user, row["roles"])
    update_password(email, password)
    set_user_company_permission(email, row["company"], is_default=True)

    return {
        "email": email,
        "roles": row["roles"],
        "company_permission": row["company"],
    }


def _ensure_roles(user, roles):
    existing_roles = {row.role for row in user.get("roles")}

    for role in roles:
        if not frappe.db.exists("Role", role):
            frappe.throw(f"Role {role} does not exist. Run ERPNext install/migrate first.")
        if role not in existing_roles:
            user.append("roles", {"role": role})

    user.save(ignore_permissions=True)
