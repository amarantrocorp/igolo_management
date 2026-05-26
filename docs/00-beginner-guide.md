# Igolo Beginner Guide

This document explains the Igolo application in simple language from start to end.

If you are feeling confused by terms like `Super Admin`, `Manager`, `BDE`, `Sales`, `Supervisor`, or by screens like quotations, BOQ, execution, billing, and platform settings, this guide is for you.

---

## 1. What This Application Is

Igolo is an ERP for an interior design business.

ERP means one system where the company manages:

- leads and customer enquiries
- quotations and pricing
- project execution
- material planning and purchase
- labor and attendance
- expenses and payments
- client updates

In simple words:

The app helps an interior company go from:

`New customer enquiry -> quotation -> project approval -> site work -> payment tracking -> project completion`

---

## 2. The Big Picture

The whole business flow inside Igolo usually looks like this:

1. A new customer enquiry comes in as a `Lead`.
2. The sales team talks to the customer and collects requirements.
3. A quotation is prepared.
4. The quotation is reviewed and approved internally.
5. The quotation is converted into a live project.
6. The execution team runs the project on site.
7. Materials, vendors, labor, and expenses are tracked.
8. The client pays in stages.
9. The project is completed and handed over.

That is the full story of the app.

---

## 3. Main Roles Explained Simply

These role names are business roles, not technical roles. Think of them as people in a real interior company.

### Super Admin

This is the top person inside one company account.

Think of this as:

- the company owner
- founder
- operations head
- director

What this role does:

- manages users and roles
- sees almost everything inside that company
- approves important actions
- checks reports, finances, projects, and settings
- can create or review quotations
- can convert approved quotations into projects

Simple meaning:

`Super Admin = boss of that company inside the app`

### Manager

This is the person who runs day-to-day operations.

Think of this as:

- project manager
- branch manager
- operations manager

What this role does:

- reviews sales progress
- approves quotations and operational actions
- manages project execution
- tracks budgets, vendors, materials, and teams
- monitors ongoing projects

Simple meaning:

`Manager = the person who makes sure the work actually moves`

### Sales

This is the person who handles the quotation and customer discussion side.

What this role does:

- talks to leads
- collects requirements
- prepares quotations
- sends quotations to customers
- follows up with customers

Simple meaning:

`Sales = the person who converts customer interest into a quotation`

### BDE

`BDE` means `Business Development Executive`.

This is often the first person who handles new enquiries.

What this role does:

- receives new leads
- calls customers
- qualifies whether the lead is serious
- updates lead status
- schedules follow-ups

Difference between `BDE` and `Sales`:

- `BDE` usually focuses more on getting and qualifying leads
- `Sales` usually focuses more on quotation and closing

In some companies, one person may do both.

Simple meaning:

`BDE = the person who handles early-stage customer enquiries`

### Supervisor

This is the site-level person.

What this role does:

- handles on-site execution
- marks attendance
- updates daily work progress
- raises material requests
- reports site issues

Simple meaning:

`Supervisor = the person physically coordinating site work`

### Client

This is the customer.

What this role does:

- views project progress
- checks quotation or project information
- tracks payments

Simple meaning:

`Client = your customer`

### Labor Lead

This is the head of a worker team.

What this role does:

- manages labor group or crew
- supports attendance and work coordination

Simple meaning:

`Labor Lead = team leader for workers`

### Platform Admin

This is different from `Super Admin`.

Most beginners get confused here.

`Super Admin` controls one company account.

`Platform Admin` controls the whole Igolo platform across many companies.

Example:

- If Igolo is sold to 50 interior companies, each company may have its own `Super Admin`.
- But only the Igolo software owner or central support team should be `Platform Admin`.

Simple meaning:

- `Super Admin = highest role inside one company`
- `Platform Admin = highest role across all companies on the platform`

---

## 4. Easy Role Comparison

| Role | Simple Meaning | Main Job |
|---|---|---|
| `Platform Admin` | Owner of the whole software platform | Manage all organizations on the platform |
| `Super Admin` | Boss of one company account | Full control inside one company |
| `Manager` | Operations/project head | Approvals, projects, budgets, execution |
| `Sales` | Quotation and closing person | Create and send quotations |
| `BDE` | Lead handling person | Capture and qualify enquiries |
| `Supervisor` | Site coordinator | Daily execution and site updates |
| `Labor Lead` | Worker team leader | Coordinate labor team |
| `Client` | Customer | View progress and payments |

---

## 5. Application Modules in Simple Language

Here is what each big part of the application means.

### CRM / Lead Management

This is where new customer enquiries are managed.

A lead may contain:

- customer name
- phone number
- email
- location
- property type
- budget
- notes

You use this section to:

- add a new enquiry
- update follow-up status
- record calls or meetings
- decide whether the customer is serious

Simple meaning:

`Lead Management = customer enquiry tracking`

### Quotation / Smart Quotation

This is where the company calculates pricing for the customer.

The quotation builder allows the team to define:

- project details
- rooms
- room items
- materials
- add-ons
- pricing
- taxes

It can also use `Floor Plan AI` to help detect rooms from an uploaded layout.

Simple meaning:

`Quotation = price proposal for the customer`

### BOQ

`BOQ` means `Bill of Quantities`.

This is a more detailed breakdown of what is included in the work.

Example:

- wardrobe size
- material type
- hardware
- ceiling work
- kitchen cabinets
- wall paneling

Simple meaning:

`BOQ = detailed item-by-item work breakdown`

### Project Execution

After a quotation is approved, it becomes a project.

Now the company tracks:

- timeline
- sprints
- site progress
- quality
- team allocation
- tasks

Simple meaning:

`Project Execution = actual work after the customer says yes`

### Inventory and Procurement

This is where materials and purchases are managed.

It includes:

- items in stock
- vendors
- purchase orders
- goods receiving
- stock issue to site

Simple meaning:

`Inventory = what materials you have`

`Procurement = what materials you need to buy`

### Labour Management

This is where the company tracks worker attendance and labor activity.

It includes:

- teams
- workers
- attendance
- payroll support

Simple meaning:

`Labour Management = worker tracking`

### Finance and Billing

This is where money is tracked.

It includes:

- client billing
- incoming payments
- project expenses
- profitability
- transaction verification

Simple meaning:

`Finance = where the money is coming from and where it is going`

### Client Portal

This is the customer-facing area.

The client can view:

- project status
- payments
- updates

Simple meaning:

`Client Portal = customer view of the project`

### Platform / Organization Settings

This is where higher-level administrative settings live.

It includes:

- user roles
- organization details
- subscriptions
- platform-wide settings

---

## 6. Start-to-End Business Flow

This section explains the entire app as one connected story.

### Stage 1: New Enquiry Comes In

A person contacts the company.

Maybe through:

- phone call
- website
- WhatsApp
- referral
- walk-in

The team creates a `Lead` in the app.

Usually handled by:

- `BDE`
- `Sales`
- `Manager`

### Stage 2: Lead Qualification

The company checks:

- is the person serious?
- what is the property type?
- what is the budget?
- what kind of interior work is needed?

The lead status changes as discussions happen.

Typical statuses:

- `NEW`
- `CONTACTED`
- `QUALIFIED`
- `NEGOTIATION`
- `LOST`
- `CONVERTED`

### Stage 3: Quotation Preparation

Once the lead is serious, the sales team prepares a quotation.

This usually includes:

- rooms
- dimensions
- scope of work
- material options
- package type
- tax and final price

Usually handled by:

- `Sales`
- sometimes `Manager`
- sometimes `Super Admin`

### Stage 4: Internal Approval

In many companies, a quotation is not final until a senior person approves it.

Usually handled by:

- `Manager`
- `Super Admin`

They check:

- pricing
- discount
- scope
- profitability

### Stage 5: Quote Sent to Client

After internal review, the quotation is shared with the customer.

The customer may:

- accept it
- reject it
- ask for changes

This may go through multiple versions.

### Stage 6: Project Creation

If the customer accepts the quotation, it is converted into a project.

This is a big step.

At this point the app moves from:

`sales mode`

to:

`execution mode`

Usually handled by:

- `Manager`
- `Super Admin`

### Stage 7: Project Planning

The company assigns:

- project manager
- supervisor
- teams
- timelines
- materials

The project is broken into stages or sprints.

Example:

- design and approvals
- civil work
- electrical and plumbing
- carpentry
- finishing
- handover

### Stage 8: Site Execution

The supervisor and team update progress regularly.

The system can track:

- daily logs
- attendance
- site photos
- issues
- quality checks
- variation orders

Usually handled by:

- `Supervisor`
- `Manager`

### Stage 9: Material and Vendor Flow

While site work is happening, the team may need materials.

That creates activity in:

- material requests
- inventory
- vendors
- purchase orders

Usually handled by:

- `Supervisor` raises need
- `Manager` approves
- procurement/admin team buys

### Stage 10: Expense and Payment Tracking

As work happens, the company tracks:

- money spent
- vendor bills
- client payments
- project wallet
- overall profitability

Usually handled by:

- `Manager`
- `Super Admin`
- finance team

### Stage 11: Project Completion

Once the work is done:

- final checks happen
- pending snags are closed
- handover is done
- final payment is tracked

Now the project is complete.

---

## 7. Real Example in Simple Story Form

Here is a real beginner-friendly example.

1. Rahul calls the company and says he wants interiors for his 3BHK flat.
2. A `BDE` creates Rahul as a lead.
3. The `BDE` or `Sales` team talks to Rahul and understands his needs.
4. The `Sales` person creates a quotation for modular kitchen, wardrobes, TV unit, false ceiling, and painting.
5. The `Manager` checks the pricing and approves it.
6. The quotation is sent to Rahul.
7. Rahul agrees.
8. The `Manager` converts that quotation into a project.
9. A `Supervisor` is assigned for site work.
10. The supervisor updates daily progress and requests materials.
11. The manager approves purchases and monitors budget.
12. The client pays stage-wise.
13. Work finishes and the project is handed over.

That is exactly how the app is supposed to be used.

---

## 8. Common Terms Explained

### Lead

A potential customer. Not yet a confirmed project.

### Client

A confirmed customer. Usually after conversion from lead.

### Quotation

A formal pricing proposal.

### BOQ

A detailed line-by-line quantity and work estimate.

### Scope of Work

What exactly is included.

Example:

- kitchen
- wardrobes
- false ceiling
- painting

### Conversion

Turning a lead or quotation into the next stage.

Examples:

- `Lead -> Client`
- `Quotation -> Project`

### Sprint

A stage or phase of execution.

### Variation Order

A change request after project work has already started.

Example:

The client first approved one wardrobe, then later asks for two more units.

### Material Request / Indent

A request raised from site asking for required materials.

### Purchase Order

A formal order sent to a vendor to buy materials.

### Wallet / Financial Health

Project-level money tracking to understand whether the project is healthy or overspending.

---

## 9. Who Uses Which Part of the App

### BDE mostly uses

- leads
- follow-ups
- customer enquiry updates

### Sales mostly uses

- leads
- smart quotation
- quotation PDF and sending

### Manager mostly uses

- quotation approval
- project conversion
- execution tracking
- budget and finance
- approvals
- materials and vendors

### Supervisor mostly uses

- project execution
- attendance
- daily logs
- material requests

### Super Admin mostly uses

- all business modules
- org settings
- users and permissions
- reports and approvals

### Platform Admin mostly uses

- platform section
- all organizations
- subscription and platform monitoring

---

## 10. Beginner FAQ

### Is Super Admin the same as Platform Admin?

No.

- `Super Admin` is the top role inside one company.
- `Platform Admin` is the top role for the whole software platform.

### Is Manager above Sales?

Yes, in business approval flow.

Sales prepares the quotation.
Manager usually approves or reviews it.

### Is BDE the same as Sales?

Not always.

- `BDE` focuses on early lead handling.
- `Sales` focuses more on quotation and closing.

Some companies combine both into one job.

### Why do we need so many roles?

Because a real interior business has many teams:

- customer handling
- quotation
- site work
- purchasing
- finance
- management

The app mirrors real business responsibilities.

### What should a beginner understand first?

Start with just this order:

1. Lead
2. Quotation
3. Approval
4. Project
5. Execution
6. Billing
7. Completion

If you understand this order, the whole app becomes much easier.

---

## 11. Suggested Reading Order

If you are still learning the app, read the docs in this order:

1. This file: `00-beginner-guide.md`
2. `01-getting-started.md`
3. `03-roles-permissions.md`
4. `04-lead-management.md`
5. `05-quotation-design.md`
6. `06-project-execution.md`
7. `07-financial-management.md`
8. `08-inventory-procurement-labour.md`
9. `10-platform-admin.md`

---

## 12. Final Summary

If you remember only one thing, remember this:

Igolo is not just a quotation app.

It is a complete interior business management system that helps a company handle:

- customer enquiry
- quotation
- approval
- project execution
- site coordination
- materials
- labor
- finance
- billing
- completion

And the roles simply represent different people in that business.

The easiest mental model is:

- `BDE` finds and qualifies the customer
- `Sales` prepares the quote
- `Manager` approves and runs operations
- `Supervisor` manages the site
- `Super Admin` controls the company account
- `Platform Admin` controls the whole software platform

---

## 13. Where This File Fits

This guide is intentionally simpler than the rest of the documentation.

Use it when:

- onboarding a new team member
- explaining the app to a non-technical person
- understanding role names
- understanding the full business flow before reading technical docs
