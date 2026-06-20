import frappe
from frappe import _
from frappe.utils import today


def create_due_task_notifications():
	"""Create one in-app notification per overdue open workflow task."""
	for task in frappe.get_all(
		"Workflow Task",
		filters={"status": ["in", ["Open", "In Progress"]], "due_date": ["<=", today()]},
		fields=["name", "subject", "assignee"],
	):
		if not task.assignee:
			continue
		subject = _("Workflow task due: {0}").format(task.subject)
		if frappe.db.exists(
			"Notification Log", {"for_user": task.assignee, "document_type": "Workflow Task", "document_name": task.name, "subject": subject}
		):
			continue

		frappe.get_doc(
			{
				"doctype": "Notification Log",
				"for_user": task.assignee,
				"type": "Alert",
				"document_type": "Workflow Task",
				"document_name": task.name,
				"subject": subject,
			}
		).insert(ignore_permissions=True)
