# CattlePro Advanced Desktop v2

## Run on Windows
1. Extract the ZIP.
2. Open the folder `CattlePro_Desktop_v2`.
3. Double-click `run.bat`, or run `python main.py` in Command Prompt.

## First login
Username: `admin`
Password: `admin123`

Change the password from Settings & Backup after first login.

## CRUD in every module
Open any module tab (Cattle, Milk, Customers, Sales, Expenses, Feed Stock, Feed Usage,
Health, Breeding, Employees). The bottom toolbar has:
- ADD NEW: opens a full data-entry form.
- VIEW DETAILS: displays the selected record.
- UPDATE SELECTED: opens the form pre-filled with selected record.
- DELETE SELECTED: asks for confirmation before deleting.
- EXPORT CSV: exports module records.

Double-clicking a table row also opens the update form.

## Database
SQLite database is created automatically in `data/cattlepro.db`.
Keep backups from Settings & Backup.
Dates should be entered as YYYY-MM-DD.


## Dashboard + CRUD
This final build keeps the richer Farm Overview dashboard and includes visible
Add New, View, Update Selected, Delete Selected and Export CSV actions in each
data module. Select a row before updating or deleting it.
