<div align="center">
  <img src="static/img/gklogo.png" alt="Gekyume CRM Logo" width="115">

# Gekyume CRM

  <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Flask-3.1-000000?style=for-the-badge&logo=flask&logoColor=white" alt="Flask">
  <img src="https://img.shields.io/badge/SQLAlchemy-2.0-D71F00?style=for-the-badge&logo=sqlalchemy&logoColor=white" alt="SQLAlchemy">
  <img src="https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white" alt="Bootstrap">
  <img src="https://img.shields.io/badge/SQLite-Database-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
</div>

---

#### Video Demo: https://youtu.be/hqXt8kP6pJk


#### Description:

**Gekyume CRM** is a lightweight, full-stack web application that combines core Customer Relationship Management (CRM) and basic Enterprise Resource Planning (ERP) features, built as my final project for Harvard University's **CS50x**. Designed for small businesses, the platform brings together lead tracking, client accounts, product catalogs, inventory movements, order management, and printable PDF invoices in one system with separate views for administrators and clients.

---

## Table of Contents

- [Project Overview & Motivation](#project-overview--motivation)
- [Key Features by Role](#key-features-by-role)
- [Project Structure & File Breakdown](#project-structure--file-breakdown)
- [Architecture & Design Choices](#architecture--design-choices)
- [Installation & Setup](#installation--setup)
- [Demo Credentials](#demo-credentials)
- [Academic Honesty & AI Usage](#academic-honesty--ai-usage)

---

## Project Overview & Motivation

The idea for Gekyume CRM came from my previous job in the operations team of a small travel agency. At that company, we did not have a central system to manage client quotes or follow up on sales. Each team member used their own templates, saved potential clients in separate spreadsheets or social media messages, and had no easy way to see which clients had been waiting too long for a reply.

Using what I learned during my Systems Engineering degree, I wanted to solve this common problem for small companies without building a huge, overly complicated CRM or ERP platform. Instead, I focused on creating a lightweight, practical hybrid system that covers the core tools a small business actually needs. Rather than making software only for travel agencies, I designed Gekyume CRM as a **flexible solution that any type of small business can use** to organize its leads, clients, inventory, orders, and basic billing in one place.

---

## Key Features by Role

### Public Visitors
- **Landing Page & Contact Form:** Explains what the platform does and includes a form (`/submit_lead`) so potential clients can request access directly.
- **Saved Theme Preference:** Visitors can switch between Light Mode and Dark Mode before logging in, and the browser remembers their choice using `localStorage`.
- **Portal Login & Password Reset Notice:** Existing users can sign in through `/login` (including a "Remember me" option) or open a brief informational modal explaining that password resets must be requested directly from an administrator.

### Administrator Role (`admin`)
- **Admin Dashboard:** Shows key metrics (total clients, total users, new clients this month, and pending orders) plus a list of the most recent clients.
- **Product & Inventory Control:** Add, edit, restock, and deactivate products. Includes low-stock alerts (`<= 6` units left) and quick links to view orders or stock history for each product.
- **Order Management & PDF Invoices:** Tracks all customer orders (`Pending`, `Processing`, `Completed`, `Cancelled`), automatically returns items to stock if an order is cancelled, and lets admins open, print, or download the light-mode PDF invoice for any completed order.
- **Stock Movements Log:** Records every inventory change (`initial`, `restock`, `delete`) with the user who made it, the date, the quantity, and a required note.
- **Client Management:** Create, edit, and delete client profiles, automatically generate secure temporary passwords for new accounts, and reset client passwords when needed.
- **Lead Management:** Collects leads from the public landing page or through a manual form. Tracks each lead's status (`New`, `Contacted`, `Dismissed`, `Converted`), shows inactivity badges (`Fresh`, `Aging`, `Stale`), and turns leads into client accounts.
- **Account Settings & Personalization:** Admins can update their name and email, switch between Light and Dark Mode, change their password, and set any admin module (such as `Leads` or `Movements`) as their default startup page.

### Client Role (`client`)
- **Client Dashboard:** Shows company details, quick links to common actions, and the client's most recent orders.
- **Product Catalog:** Lets clients view active products, check available stock, and place orders with quantity validation.
- **Order History & Cancellation:** Clients can check their past orders, cancel orders that are still `Pending` (which returns the units to stock), and open details for completed orders.
- **PDF Invoices:** Completed orders generate a clean invoice that clients can print or download as a light-mode PDF file.
- **Account Settings:** Users can edit their contact details, switch between Light and Dark Mode, choose which page opens first after login, and change their password.

---

## Project Structure & File Breakdown

```text
gekyume-crm/
├── .devcontainer/          # VS Code Dev Container configuration for containerized development
├── static/
│   ├── css/
│   │   └── styles.css      # Expandable sidebar, theme styles, print layout rules, and helper classes
│   ├── img/
│   │   ├── favicon.ico     # Browser tab icon
│   │   └── gklogo.png      # Gekyume CRM brand logo used across the UI and README
│   └── js/
│       └── script.js       # Theme API sync, live search filters, clipboard copy, and PDF export
├── templates/
│   ├── _macros.html        # Reusable Jinja2 macros (nav_pill, switch_button, avatar_badge)
│   ├── base.html           # Main layout with sidebar, top navbar, flash alerts, and mobile menu
│   ├── clients.html        # Client cards, edit modals, and temporary password modal
│   ├── dashboard.html      # Role-based home view (KPI cards for admins, recent orders for clients)
│   ├── home.html           # Public landing page with hero section, features, and lead form
│   ├── invoice.html        # Printable invoice page with PDF download button
│   ├── leads.html          # Lead cards with status controls, inactivity badges, and conversion modals
│   ├── login.html          # Login page with show/hide password button and password help modal
│   ├── movements.html      # Stock movement history table and detail modals
│   ├── orders.html         # Order list table, status controls, and order detail modals
│   ├── products.html       # Product catalog with buy forms for clients and restock/delete modals for admins
│   └── settings.html       # Account settings page with Profile, Preferences, and Security tabs
├── .dockerignore           # Excludes unnecessary local files when building the Docker image
├── .env.example            # Example environment file showing the required SECRET_KEY variable
├── .gitattributes          # Ensures consistent line endings across Windows and Linux
├── .gitignore              # Keeps virtual environments, local SQLite databases, and .env out of Git
├── Dockerfile              # Docker image setup based on python:3.11-slim
├── README.md               # Project documentation, design explanations, and setup instructions
├── app.py                  # Application factory, configuration, and all 26 Flask routes
├── docker-compose.yml      # Docker Compose configuration running the app on port 5000
├── extensions.py           # Shared SQLAlchemy, Flask-Login, and CSRFProtect instances
├── helpers.py              # Password generator, @admin_required decorator, and Jinja time filter
├── models.py               # SQLAlchemy database models, relationships, and helper properties
├── requirements.txt        # List of required Python libraries
└── seed.py                 # Setup script that creates the default administrator account
```

---

## Architecture & Design Choices

1. **Role-Based Dashboard & Fault-Tolerant Metrics (`dashboard.html` & `app.py`):**
   - When users log into a business system, they need a clear summary right away. For administrators, I designed KPI cards (total clients, total users, new clients this month, and pending orders) so they can quickly notice new sign-ups or pending sales and take action. For clients, the dashboard highlights recent orders and quick links to their profile and order history, giving the platform a fresh, personalized feel.
   - To keep the dashboard reliable, each KPI query in `app.py` runs inside its own `try/except` block and passes a `has_errors` flag to `dashboard.html`. If one database query fails, that specific card displays a dash (`—`) and a single warning banner appears at the top, while the rest of the dashboard still renders normally instead of crashing the whole page.
   - Early in planning, I also considered building a real-time alert center for backend issues, but because I developed this project alone within a fixed schedule, I kept the scope focused on essential metrics and graceful error handling.

2. **Protecting Historical Data in Production (`models.py` & `app.py`):**
   - **Saving Price Copies in `OrderItem`:** Like modern e-commerce platforms, product prices and currency exchange rates change over time. Each order item saves a copy of the product's unit `price` at the exact moment of purchase so that future price updates never change the totals on past orders or invoices.
   - **Soft Delete for Products:** Based on business modeling principles I learned at university, real business systems should never permanently delete records from a production database because companies need audit trails—knowing *when*, *how*, and *why* an item was removed, and recovering it if a staff member made a mistake. Deleting a product sets `is_active = False`, sets `stock` to `0`, and logs a `delete` entry in `MovementStock`, keeping past invoices and inventory history intact.
   - **Blocking Deletion of Clients with Orders:** Administrators cannot delete a client who already has orders in the system, preventing broken financial records.

3. **Closed Onboarding & Application Security (`app.py`, `helpers.py`, `extensions.py`):**
   - **Admin-Controlled Accounts:** Unlike a public online store where anyone can sign up, companies use closed internal portals where administrators only grant access after a formal request or closed deal. Public registration is disabled, and administrators create client accounts using random 8-character passwords generated with Python's secure `secrets` module. The temporary password appears once in a modal with a copy button, and users can set their own password later under *Settings > Security* (in a full production environment, sending encrypted password-reset links by email would be the next step).
   - **CSRF & IDOR Protection:** `Flask-WTF` protects all forms and JavaScript `fetch` requests against Cross-Site Request Forgery (CSRF) using a `<meta name="csrf-token">` tag. In addition, routes like `/orders/<id>/cancel` and `/orders/<id>/invoice` check that the logged-in client actually owns that order before allowing access, preventing Insecure Direct Object Reference (IDOR) issues.

4. **Lead Inactivity Tracking Without Extra Clutter (`models.py`, `helpers.py`, `leads.html`):**
   - Instead of adding a global notification bell dropdown to the top bar—which would crowd the interface and add extra read/unread logic—I placed inactivity indicators directly inside the **Leads** page. Each lead card shows a relative time label (`timeago` filter, such as *"4 hours ago"* or *"2 days ago"*) together with automatic status badges (`Fresh`, `Aging` after 1 day, and `Stale` after 2 or more days via `Lead.days_inactive`), helping sales staff spot neglected leads immediately.

5. **Light-Mode PDF Invoices (`invoice.html`, `script.js`, `styles.css`):**
   - At first, I tried taking simple screenshots of the invoice page, which looked bad when Dark Mode was turned on. Because commercial invoices are always white for easy reading and to save printer ink when printed on paper, I used `html2pdf.js` with an `onclone` function that temporarily sets `data-bs-theme="light"` on the cloned invoice. Combined with `@media print` CSS rules that hide the sidebar and buttons, users always get a clean white PDF without flashing white on their screen.

6. **Easy Navigation & User Preferences (`base.html`, `styles.css`, `settings.html`):**
   - **Expandable Sidebar:** Instead of making users click a button every time to open or close the menu, `#sidebar` expands smoothly from `66px` to `195px` when you move the mouse over it, and turns into a slide-out menu on mobile devices.
   - **Dark Mode Without White Flashes & Custom Start Page:** Because bright white interfaces can cause eye strain during long work sessions, I added a full Dark Mode. Logged-in users save their `dark_mode` setting in the database via `/update_theme`, while a small script in `<head>` reads `localStorage` for public pages so the screen does not flash white between page loads. Users can also choose their `default_view` after login (for example, opening `Leads` or `Products` directly).

7. **SQLite, SQLAlchemy & Docker (`Dockerfile`, `docker-compose.yml`):**
   - Using SQLite (learned in CS50x) paired with SQLAlchemy ORM allowed me to work with database tables as clean Python objects while keeping the code ready to switch to PostgreSQL later if needed (`libpq-dev` is already included in the container). Packing the app with Docker solved a practical need during development: switching smoothly between my desktop PC and laptop without reinstalling libraries or environment variables every time, while also giving anyone testing the project a consistent setup.

---

## Installation & Setup

### 1. Get the Project & Create `.env`

If you are cloning from GitHub, clone the repository first; if you are testing directly inside the submitted project folder, start at `cp .env.example .env` (because `.env` is ignored by `.gitignore`):

```bash
git clone https://github.com/KevMenvi999/gekyume-crm.git
cd gekyume-crm
cp .env.example .env
```

Open `.env` and replace the placeholder text with any secret key string:

```env
SECRET_KEY="your-secret-key-here"
```

### Option A: Run with Docker Compose

Make sure Docker Desktop or Docker Engine is running, then build and start the container:

```bash
docker compose up --build -d
```

Create the default administrator user in the database:

```bash
docker compose exec web python seed.py
```

Open your browser and go to **`http://localhost:5000`**.

### Option B: Run Locally or in GitHub Codespaces (Python Virtual Environment)

If you prefer running the project without Docker:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python seed.py
flask run --host=0.0.0.0 --port=5000
```

---

## Demo Credentials

After running `seed.py`, you can log in to the administrator panel with:

- **Email:** `david@gekyume.com`
- **Password:** `cs50x2026`
- **Role:** `admin`

To test the **Client Portal**, log in as the administrator, go to **Clients** (or convert a lead from **Leads**), create a new client, copy the temporary password shown in the confirmation modal, and log in using that client's email address.

---

## Academic Honesty & AI Usage

In accordance with the **CS50x Academic Honesty** policy, all system architecture, database design, and core application logic are my own work. **Google Gemini** and **GitHub Copilot** were used as learning aids, debugging tools, and code reviewers—including help organizing the outline of this `README.md`—and every section where AI assistance was used in the code is clearly documented with inline comments. In addition, **Claude Code** was used briefly during initial setup only to generate a local workspace context file (`CLAUDE.md`), without writing any application code.