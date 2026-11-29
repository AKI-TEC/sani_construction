# Sani Construction — User Guide

## 1. Sign in

Open the application at `http://127.0.0.1:5000` and sign in with your username or email and password.

The application protects the main modules behind authentication. Use the theme button in the top-right corner to switch between light and dark mode.

## 2. Dashboard

The dashboard is the main starting point. It provides access to the active business modules:

- Expense — record and review business expenses.
- Labour — manage team members and wages.
- Attendance — record daily or date-range attendance.
- Sales — create quotations and invoices.
- Purchase — record supplier bills and GST input.
- GST — review tax reports and ledgers.
- Projects — manage projects and delivery status.
- Accounting — review financial activity.
- Settings — configure company and document details.

![Dashboard](screenshots/dashboard.png)

## 3. Create a quotation

Open **Sales → Create quotation**.

### Sales type

- **GST Sales** shows tax fields, HSN/SAC fields, GST calculation, and requires the customer GSTIN.
- **Simple Sales** hides GST-specific fields and does not require the customer GSTIN.

### Customer and document details

Enter the customer name and quotation dates. The form also supports:

- Customer GSTIN / UIN
- Waybill No.
- Mode/Terms of Payment
- Buyer’s Order No.
- Buyer’s Order Date
- Terms of Delivery

These payment and delivery fields are stored separately and appear in their corresponding invoice/quotation sections.

![Quotation form](screenshots/quotation-form.png)

### Add items

For each item or service:

1. Enter the description.
2. Enter HSN/SAC when GST Sales is selected.
3. Enter quantity, unit, and unit price.
4. Use **Add item** for additional rows.
5. Choose a percentage or fixed-amount discount.

The pricing summary updates the subtotal, discount, taxable value, GST, and grand total.

## 4. Quotation and invoice documents

Saved quotations can be reviewed from the Sales module and converted to invoices when appropriate. Printed documents include:

- Job Bill / GST Invoice heading
- Company logo, description, address, contact details, and GSTIN
- Customer GSTIN and buyer details
- Waybill number
- Mode/Terms of Payment
- Buyer’s Order No. and date
- Terms of Delivery
- Work Details
- Item particulars, HSN/SAC, quantity, unit, rate, and amount
- Tax summary and amount in words

Use the document’s **Print / Save PDF** action to print or export it as a PDF.

## 5. Work Details

Use the **Work details** field on the quotation form for scope, site, or job notes. The text is printed in the Work Details area of the quotation or invoice.

## 6. Company settings

Open **Settings** to maintain the company identity used throughout the application:

- Company name and business description
- Logo
- Address and contact information
- Country, currency, language, and timezone
- GST registration number, PAN, and tax preferences
- Bank account details
- Quotation and invoice configuration
- Branding and document appearance

Company settings changes are password-protected for administrators.

![Company settings](screenshots/settings.png)

## 7. Dark mode

Use the top-right theme button to switch themes. Dark mode includes adjusted colors for forms, item dropdowns, autocomplete suggestions, buttons, borders, and summary panels.

![Quotation form in dark mode](screenshots/quotation-form-dark.png)

## 8. Local development

Install dependencies, configure `DATABASE_URL` in `.env`, then run:

```bash
flask --app run.py db upgrade
flask --app run.py run --debug
```

Open `http://127.0.0.1:5000` in a browser.

For a new local database, initialize the schema and create an administrator using the commands described in the project [README](../README.md).

## 9. Responsive use

The interface is designed for desktop and mobile screens. On smaller screens, forms stack vertically, item rows reflow, and the bottom navigation remains available for the main actions.
