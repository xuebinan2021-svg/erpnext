import frappe
from frappe import _


ALLOWED_TRANSITIONS = {
	"New": {"Identified", "Incomplete", "Cancelled", "Suspended"},
	"Incomplete": {"Identified", "Cancelled", "Suspended"},
	"Identified": {"Quotation Pending", "Cancelled", "Suspended"},
	"Quotation Pending": {"Quotation Approval Pending", "Cancelled", "Suspended"},
	"Quotation Approval Pending": {"Quoted", "Quotation Rejected", "Suspended"},
	"Quotation Rejected": {"Quotation Pending", "Cancelled", "Suspended"},
	"Quoted": {"Customer Confirmed", "Cancelled", "Suspended"},
	"Customer Confirmed": {"To Procure / To Stock", "Cancelled", "Suspended"},
	"To Procure / To Stock": {"Arrived", "Procurement Delayed", "Arrival Delayed", "Suspended"},
	"Procurement Delayed": {"To Procure / To Stock", "Cancelled", "Suspended"},
	"Arrival Delayed": {"Arrived", "To Procure / To Stock", "Cancelled", "Suspended"},
	"Arrived": {"To Deliver", "Delivery Delayed", "Suspended"},
	"Delivery Delayed": {"To Deliver", "Cancelled", "Suspended"},
	"To Deliver": {"Delivered", "Suspended"},
	"Delivered": {"Invoiced", "Delivery Delayed", "Suspended"},
	"Invoiced": {"Paid", "Outstanding Balance", "Suspended"},
	"Outstanding Balance": {"Paid", "Suspended"},
	"Paid": {"Closed"},
	"Suspended": set(),
	"Cancelled": set(),
	"Closed": set(),
}


def advance_request(request, next_status, remarks=None):
	if next_status not in ALLOWED_TRANSITIONS.get(request.status, set()):
		frappe.throw(_("Cannot move an after-sales request from {0} to {1}.").format(request.status, next_status))

	if next_status == "Suspended":
		request.status_before_suspend = request.status
	request.status = next_status
	if remarks:
		request.add_activity("Workflow Updated", remarks)
	request.save()
	return request.status
