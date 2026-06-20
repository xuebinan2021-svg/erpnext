# After Sales Workflow

A Frappe custom app that adds a sales and after-sales workflow to ERPNext.

## Development

From a Frappe Bench that contains ERPNext:

```sh
bench get-app /path/to/after_sales_workflow
bench --site <site-name> install-app after_sales_workflow
bench --site <site-name> migrate
```

The first delivery provides the `After Sales Request` DocType. Frappe exposes
standard CRUD endpoints for it at `/api/resource/After%20Sales%20Request`.
