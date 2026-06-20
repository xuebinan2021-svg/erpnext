app_name = "after_sales_workflow"
app_title = "After Sales Workflow"
app_publisher = "xuebinan2021-svg"
app_description = "Sales and after-sales workflow for ERPNext"
app_email = ""
app_license = "GPL-3.0-or-later"

scheduler_events = {
	"daily": ["after_sales_workflow.tasks.create_due_task_notifications"],
}
