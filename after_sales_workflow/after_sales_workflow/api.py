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


@frappe.whitelist()
def check_inventory(after_sales_request, requirement_item, warehouse):
	request = get_request(after_sales_request)
	item = frappe.get_doc("Requirement Item", requirement_item)
	if item.parent != request.name or item.parenttype != "After Sales Request":
		frappe.throw(_("The requirement item does not belong to this request."))

	bin_qty = frappe.db.get_value(
		"Bin", {"item_code": item.item_code, "warehouse": warehouse}, ["actual_qty", "reserved_qty"], as_dict=True
	) or {"actual_qty": 0, "reserved_qty": 0}
	available_qty = max((bin_qty.actual_qty or 0) - (bin_qty.reserved_qty or 0), 0)
	result = "Available" if available_qty >= item.qty else "Partially Available" if available_qty else "Unavailable"

	check = frappe.get_doc(
		{
			"doctype": "Inventory Check",
			"after_sales_request": request.name,
			"requirement_item": item.name,
			"item_code": item.item_code,
			"warehouse": warehouse,
			"required_qty": item.qty,
			"available_qty": available_qty,
			"reserved_qty": bin_qty.reserved_qty or 0,
			"result": result,
			"checked_on": now_datetime(),
		}
	)
	check.insert()
	frappe.db.set_value("Requirement Item", item.name, "stock_status", result)
	request.db_set("status", "To Procure / To Stock")
	return check.name


@frappe.whitelist()
def create_purchase_task(after_sales_request, requirement_item, supplier=None, expected_arrival_date=None):
	request = get_request(after_sales_request)
	item = frappe.get_doc("Requirement Item", requirement_item)
	if item.parent != request.name or item.parenttype != "After Sales Request":
		frappe.throw(_("The requirement item does not belong to this request."))

	purchase_task = frappe.get_doc(
		{
			"doctype": "Purchase Task",
			"after_sales_request": request.name,
			"requirement_item": item.name,
			"item_code": item.item_code,
			"qty": item.qty,
			"supplier": supplier,
			"expected_arrival_date": expected_arrival_date,
		}
	)
	purchase_task.insert()
	request.db_set("status", "To Procure / To Stock")
	return purchase_task.name
