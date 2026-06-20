import frappe
from frappe import _
from frappe.utils import cint, now_datetime, today

from after_sales_workflow.workflow import advance_request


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


def assert_read_permission(doctype, name):
	frappe.has_permission(doctype, "read", name, throw=True)


@frappe.whitelist()
def record_arrival(after_sales_request, purchase_receipt, purchase_task=None, item_code=None, received_qty=None):
	request = get_request(after_sales_request)
	assert_read_permission("Purchase Receipt", purchase_receipt)
	if purchase_task:
		purchase_task_doc = frappe.get_doc("Purchase Task", purchase_task)
		if purchase_task_doc.after_sales_request != request.name:
			frappe.throw(_("The purchase task does not belong to this request."))
		purchase_task_doc.status = "Arrived"
		purchase_task_doc.save()

	arrival = frappe.get_doc(
		{
			"doctype": "Arrival Record",
			"after_sales_request": request.name,
			"purchase_task": purchase_task,
			"purchase_receipt": purchase_receipt,
			"item_code": item_code,
			"received_qty": received_qty,
		}
	)
	arrival.insert()
	request.db_set("purchase_receipt", purchase_receipt)
	request.db_set("status", "Arrived")
	return arrival.name


@frappe.whitelist()
def record_delivery(after_sales_request, delivery_note):
	request = get_request(after_sales_request)
	assert_read_permission("Delivery Note", delivery_note)
	request.db_set("delivery_note", delivery_note)
	request.db_set("status", "Delivered")
	return delivery_note


@frappe.whitelist()
def record_invoice(after_sales_request, sales_invoice):
	request = get_request(after_sales_request)
	assert_read_permission("Sales Invoice", sales_invoice)
	request.db_set("sales_invoice", sales_invoice)
	request.db_set("status", "Invoiced")
	return sales_invoice


@frappe.whitelist()
def record_payment(after_sales_request, payment_entry, fully_paid=1):
	request = get_request(after_sales_request)
	assert_read_permission("Payment Entry", payment_entry)
	request.db_set("payment_entry", payment_entry)
	request.db_set("status", "Paid" if cint(fully_paid) else "Outstanding Balance")
	return payment_entry


@frappe.whitelist()
def create_workflow_task(after_sales_request, task_type, subject, assignee, due_date=None):
	request = get_request(after_sales_request)
	task = frappe.get_doc(
		{
			"doctype": "Workflow Task",
			"after_sales_request": request.name,
			"task_type": task_type,
			"subject": subject,
			"assignee": assignee,
			"due_date": due_date,
		}
	)
	task.insert()
	return task.name


@frappe.whitelist()
def get_workflow_dashboard():
	frappe.only_for(("Sales Manager", "System Manager"))
	statuses = frappe.get_all(
		"After Sales Request", fields=["status", "count(name) as count"], group_by="status", order_by="status"
	)
	overdue_tasks = frappe.db.count("Workflow Task", {"status": ["in", ["Open", "In Progress"]], "due_date": ["<=", today()]})
	return {"statuses": statuses, "overdue_tasks": overdue_tasks}


@frappe.whitelist()
def advance_workflow(after_sales_request, status, remarks=None):
	request = get_request(after_sales_request)
	return advance_request(request, status, remarks)
