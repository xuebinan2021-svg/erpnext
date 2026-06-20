import frappe
from frappe import _
from frappe.utils import cint, now_datetime


def get_request(name):
	request = frappe.get_doc("After Sales Request", name)
	request.check_permission("write")
	return request


@frappe.whitelist()
def create_quotation(after_sales_request):
	request = get_request(after_sales_request)
	if request.status not in {"Identified", "Quotation Rejected"}:
		frappe.throw(_("Only identified or rejected requests can be quoted."))
	if not request.requirement_items:
		frappe.throw(_("Add at least one requirement item before creating a quotation."))
	if not request.company:
		frappe.throw(_("Set a company before creating a quotation."))

	quotation = frappe.get_doc(
		{
			"doctype": "Quotation",
			"quotation_to": "Customer",
			"party_name": request.customer,
			"company": request.company,
			"items": [
				{"item_code": item.item_code, "qty": item.qty, "uom": item.uom, "description": item.description}
				for item in request.requirement_items
			],
		}
	)
	quotation.insert()
	request.db_set("quotation", quotation.name)
	request.db_set("status", "Quotation Pending")
	return quotation.name


@frappe.whitelist()
def submit_quotation_for_approval(after_sales_request, approver):
	request = get_request(after_sales_request)
	if not request.quotation:
		frappe.throw(_("Create a quotation before submitting it for approval."))

	approval = frappe.get_doc(
		{
			"doctype": "Quotation Approval",
			"after_sales_request": request.name,
			"quotation": request.quotation,
			"approver": approver,
		}
	)
	approval.insert()
	request.db_set("status", "Quotation Approval Pending")
	return approval.name


@frappe.whitelist()
def decide_quotation_approval(approval_name, approved, remarks=None):
	approval = frappe.get_doc("Quotation Approval", approval_name)
	if approval.approver != frappe.session.user and not frappe.has_role("System Manager"):
		frappe.throw(_("Only the assigned approver can make this decision."), frappe.PermissionError)
	if approval.status != "Pending":
		frappe.throw(_("This quotation approval has already been decided."))

	approval.status = "Approved" if cint(approved) else "Rejected"
	approval.decision_on = now_datetime()
	approval.remarks = remarks
	approval.save()

	request = frappe.get_doc("After Sales Request", approval.after_sales_request)
	request.db_set("status", "Quoted" if approval.status == "Approved" else "Quotation Rejected")
	return approval.status
