# Sales and After-sales Workflow

## Roles

| Responsibility | Existing ERPNext role |
| --- | --- |
| Intake and quotation | Sales User / Sales Manager |
| After-sales processing | Support Team |
| Purchasing | Purchase User / Purchase Manager |
| Inventory | Stock User / Stock Manager |
| Management dashboard | Sales Manager / System Manager |
| Delivery and finance documents | Delivery User, Accounts User and their managers |

## State flow

`New → Identified → Quotation Pending → Quotation Approval Pending → Quoted → Customer Confirmed → To Procure / To Stock → Arrived → To Deliver → Delivered → Invoiced → Paid → Closed`

Exceptional states are `Cancelled`, `Incomplete`, `Quotation Rejected`,
`Procurement Delayed`, `Arrival Delayed`, `Delivery Delayed`, `Outstanding Balance`,
and `Suspended`. `advance_workflow` enforces allowed transitions. A suspended
request retains its previous state and resumes to it.

## Verification

1. Install the app and run `bench --site <site-name> migrate`.
2. Create a Customer and Contact linked to that Customer.
3. Create an After Sales Request, add one or more Requirement Items, then save.
4. Use the standard REST CRUD endpoint or Desk form to read and update the request.
5. Create a quotation with `create_quotation`, submit an approval, then decide it as its assigned approver.
6. Perform an inventory check and create a purchase task. Link a Purchase Receipt as an arrival record.
7. Link a Delivery Note, Sales Invoice and Payment Entry. The request moves to `Delivered`, `Invoiced`, then `Paid`.
8. Create an overdue Workflow Task and run `bench --site <site-name> execute after_sales_workflow.tasks.create_due_task_notifications` to verify the in-app reminder.

## Tests

```sh
bench --site <site-name> run-tests --app after_sales_workflow
```
