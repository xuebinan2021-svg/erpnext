# After Sales Workflow

A Frappe custom app that adds a sales and after-sales workflow to ERPNext.

## Included capabilities

- `After Sales Request` intake, customer/contact matching, Desk CRUD, filters, search and activity timeline.
- Requirement items, ERPNext Quotation integration and quotation approval records.
- Inventory checks, purchase tasks, arrival records and links to ERPNext delivery, invoice and payment documents.
- Workflow tasks, daily in-app overdue reminders and an After Sales Dashboard.
- Native Frappe attachment support and a structured After Sales Activity audit trail.

## Installation

From a Frappe Bench that contains ERPNext:

```sh
bench get-app /path/to/after_sales_workflow
bench --site <site-name> install-app after_sales_workflow
bench --site <site-name> migrate
```

Open `/app/after-sales-request` after migration. The management dashboard is
available at `/app/after-sales-dashboard`.

## API

Frappe exposes standard CRUD at `/api/resource/After%20Sales%20Request`.
The app also provides whitelisted methods under `/api/method/after_sales_workflow.api.*`, including:

- `create_quotation`, `submit_quotation_for_approval`, `decide_quotation_approval`
- `check_inventory`, `create_purchase_task`, `record_arrival`
- `record_delivery`, `record_invoice`, `record_payment`
- `create_workflow_task`, `advance_workflow`, `get_workflow_dashboard`

See [docs/WORKFLOW.md](docs/WORKFLOW.md) for states, roles and verification.
