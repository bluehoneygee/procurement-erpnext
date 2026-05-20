frappe.query_reports["PAAS Purchase Invoice"] = {
	filters: [
		{ fieldname: "company", label: __("Company"), fieldtype: "Link", options: "Company" },
		{ fieldname: "vessel", label: __("Vessel"), fieldtype: "Link", options: "PAAS Vessel" },
		{ fieldname: "status", label: __("Status"), fieldtype: "Data" },
		{ fieldname: "from_date", label: __("From Date"), fieldtype: "Date" },
		{ fieldname: "to_date", label: __("To Date"), fieldtype: "Date" },
	],
};
