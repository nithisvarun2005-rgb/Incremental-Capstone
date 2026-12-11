# FoodExpress

FoodExpress is a Python-based, menu-driven food delivery management application backed by Microsoft SQL Server. It provides console operations for managing customers, restaurants, menu items, delivery riders, orders, and order items. It also includes domain operations, report generation, and a concurrency demonstration.

## Features

- **Customer management:** Retrieve, list, add, update, and delete customer records.
- **Restaurant management:** Manage restaurant details, cuisine, city, and hourly capacity.
- **Menu management:** Maintain restaurant menu items and their prices.
- **Rider management:** Manage rider details, vehicle type, and availability status.
- **Order management:** Create and manage orders, calculate order totals, and perform order-related checks.
- **Order-item management:** Maintain the menu items and quantities associated with orders.
- **Domain operations:** Run application-level food delivery operations.
- **Reports:** Generate summaries such as top-selling items, busiest restaurants, average delivery time, idle riders, revenue by restaurant, and frequent customers.
- **Concurrency demo:** Demonstrates concurrent tasks using Python's `ThreadPoolExecutor`.

## Technology Stack

- Python 3.12 (the included virtual-environment artifacts indicate Python 3.12)
- Microsoft SQL Server
- `pyodbc` for database connectivity
- SQL Server ODBC Driver 17 or 18
- `pytest` for tests

## Project Structure

```text
FoodExpress/
├── config/
│   └── db.properties
├── dao/
│   ├── customer_service.py
│   ├── database_context.py
│   ├── interfaces.py
│   ├── menu_item_service.py
│   ├── order_item_service.py
│   ├── order_service.py
│   ├── report_generator.py
│   ├── restaurant_service.py
│   └── rider_service.py
├── entity/
│   ├── customer.py
│   ├── menu_item.py
│   ├── order.py
│   ├── order_item.py
│   ├── person.py
│   ├── restaurant.py
│   └── rider.py
├── exception/
│   └── exceptions.py
├── main/
│   └── main_module.py
├── Sql/
│   └── schema.sql
├── tests/
│   ├── test_entities.py
│   └── test_services_and_utils.py
├── util/
│   ├── db_connection.py
│   └── property_util.py
├── requirements.txt
└── README.md
```

## Prerequisites

Install or have access to:

1. Python 3.10 or later (Python 3.12 is the version reflected in the supplied environment files).
2. Microsoft SQL Server, with permission to create a database and tables.
3. SQL Server Management Studio (SSMS), Azure Data Studio, or another SQL query tool.
4. Microsoft ODBC Driver 17 or 18 for SQL Server.
5. Git (optional, for cloning the repository).

## Database Setup

The database schema and sample records are defined in `Sql/schema.sql`.

1. Start your SQL Server instance.
2. Open `Sql/schema.sql` in SSMS or your SQL query editor.
3. Execute the script. It creates the `FoodExpressDB` database, creates the tables, defines primary-key and foreign-key relationships and check/default constraints, and inserts sample records.
4. Confirm that `FoodExpressDB` has been created and that the tables contain the sample data.

The script creates these tables:

| Table | Purpose |
|---|---|
| `Customer` | Customer contact and address details |
| `Restaurant` | Restaurant name, cuisine, city, and hourly capacity |
| `Rider` | Delivery rider and vehicle details, including status |
| `MenuItem` | Menu items, prices, and their restaurants |
| `[Order]` | Customer orders, restaurant, assigned rider, status, and total |
| `OrderItem` | Menu items and quantities included in an order |

The sample script inserts 10 customers, 10 restaurants, 10 riders, 20 menu items, 100 orders, and 200 order-item records.

### Database relationships

- One customer can place many orders.
- One restaurant can have many menu items and receive many orders.
- One rider can be assigned to many orders.
- One order can contain many order items.
- One menu item can appear in many order items.

The schema uses SQL Server `IDENTITY(1,1)` primary keys. It also checks that menu-item prices are non-negative and order-item quantities are greater than zero. Rider status defaults to `Offline`, and order status defaults to `Placed`.

> **Note:** The table is named `[Order]` in SQL Server because `ORDER` is a SQL keyword.

## Configure the Database Connection

The application reads its connection settings from `config/db.properties`. The supplied `property_util.py` supports either SQL Server Windows authentication or SQL Server username/password authentication.

Ensure that `config/db.properties` contains plain key-value properties (not PowerShell commands). For example, for Windows authentication:

```properties
hostname=localhost
port=1433
database=FoodExpressDB
username=
password=
driver=ODBC Driver 17 for SQL Server
trusted_connection=yes
trust_server_certificate=yes
```

If your system has ODBC Driver 18 installed, you can set `driver=ODBC Driver 18 for SQL Server`.

For SQL Server username/password authentication, provide the credentials and set `trusted_connection=no`:

```properties
hostname=localhost
port=1433
database=FoodExpressDB
username=YOUR_SQL_SERVER_USERNAME
password=YOUR_SQL_SERVER_PASSWORD
driver=ODBC Driver 17 for SQL Server
trusted_connection=no
trust_server_certificate=yes
```

Replace the example values with your local SQL Server settings. Do not commit real passwords or other secrets to version control.

## Installation

Open a terminal in the directory containing `requirements.txt` (the inner `FoodExpress` project directory).

### Windows PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks virtual-environment activation, you can run the Python executable directly without activating it:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the Application

From the project directory (the directory containing the `dao`, `entity`, `main`, and `util` folders), run:

```powershell
python -m main.main_module
```

Or, if using the virtual environment on Windows:

```powershell
.\.venv\Scripts\python.exe -m main.main_module
```

The application opens a console menu with these top-level options:

| Option | Operation |
|---|---|
| 1 | Customer operations |
| 2 | Restaurant operations |
| 3 | Menu item operations |
| 4 | Rider operations |
| 5 | Order operations |
| 6 | Order item operations |
| 7 | Domain operations |
| 8 | Reports |
| 9 | Concurrency demo |
| 0 | Exit |

Follow the prompts displayed in the terminal to select an operation and enter the required record details.

## Run Tests

From the project directory, run:

```powershell
python -m pytest
```

To run a particular test file:

```powershell
python -m pytest tests/test_entities.py
python -m pytest tests/test_services_and_utils.py
```

## Troubleshooting

- **`ModuleNotFoundError: No module named 'main'`** — Run the command from the inner project directory, the one that contains the `main` folder. Then execute `python -m main.main_module`.
- **Database connection failed** — Check that SQL Server is running, the server name and port are correct, `FoodExpressDB` exists, and the configured authentication method is valid.
- **ODBC driver not found** — Install the Microsoft SQL Server ODBC Driver configured in `db.properties`, or change the `driver` property to a driver installed on your computer.
- **Login or permission error** — Verify the SQL Server credentials or Windows account permissions. Ensure the account can access `FoodExpressDB`.
- **Missing Python package** — Activate the virtual environment and run `pip install -r requirements.txt`.

## Important Notes

- Run commands from the inner `FoodExpress` application directory, not from the outer folder that may contain the repository metadata or other files.
- The database script creates the database and inserts sample data. Review it before running it again against an existing database.
- Keep database passwords private. Use local configuration and avoid committing credentials.
- The README describes the functionality and setup reflected in the supplied project files.
