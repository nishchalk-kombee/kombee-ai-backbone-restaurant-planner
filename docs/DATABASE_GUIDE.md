# PostgreSQL End-to-End Setup Guide for Beginners

This guide is written for a beginner who wants to go from "PostgreSQL is installed" to "my project is running with a real PostgreSQL database".

It is tailored to this project, where Restaurant Planner reads data from PostgreSQL through the environment variable:

```env
KOMBEE_RESTAURANT_DATABASE_URL=postgresql://postgres:postgres@localhost:5432/kombee_hackathon
```

## 1. What PostgreSQL Is

PostgreSQL is a relational database management system.

That means:
- data is stored in tables
- tables have rows and columns
- tables can be related using keys
- you query data using SQL

For this project, PostgreSQL stores:
- `users`
- `products`
- `orders`
- `order_details`

The application reads from those tables to generate ingredient planning recommendations.

## 2. Local PostgreSQL Setup After Installation

Since PostgreSQL is already installed, the next goal is to make sure it is actually running and that you can connect to it.

### 2.1 Check if the PostgreSQL service is running

Open PowerShell and run:

```powershell
Get-Service *postgres*
```

What you want to see:
- service exists
- status is `Running`

If it is not running, start it:

```powershell
Start-Service -Name postgresql*
```

If wildcard start does not work on your machine, open `services.msc`, find the PostgreSQL service, and start it manually.

### 2.2 Open PostgreSQL tools

PostgreSQL usually installs these tools:
- `psql` = command line client
- `pgAdmin` = graphical interface

As a beginner, it helps to know both, but `psql` is enough for learning and project setup.

To open `psql`, you can use:
- SQL Shell (`psql`) from the Start Menu
- or terminal if `psql` is in your PATH

Test it:

```powershell
psql --version
```

If this fails, use the SQL Shell app from the Start Menu.

## 3. Connect to PostgreSQL for the First Time

You usually log in with the default admin user called `postgres`.

Example command:

```powershell
psql -U postgres -h localhost -p 5432 postgres
```

It will ask for the password you set during installation.

If login works, you will see a prompt like:

```text
postgres=#
```

That means you are connected.

## 4. Basic PostgreSQL Commands You Should Know

Inside `psql`, these commands are very useful:

```sql
\l
```
Lists all databases.

```sql
\du
```
Lists all users/roles.

```sql
\c database_name
```
Connects to another database.

```sql
\dt
```
Shows tables in the current database.

```sql
\d table_name
```
Shows the structure of a table.

```sql
SELECT version();
```
Shows the PostgreSQL version.

```sql
\q
```
Quits `psql`.

Important rule:
- `psql` meta-commands start with `\`
- SQL statements end with `;`

## 5. Create a Database and User from Scratch

You can use the default `postgres` user for local development, but a better habit is to create a separate project user.

### 5.1 Create a new user

Login as `postgres`, then run:

```sql
CREATE USER kombee_user WITH PASSWORD 'strong_password_here';
```

### 5.2 Create the project database

```sql
CREATE DATABASE kombee_hackathon OWNER kombee_user;
```

### 5.3 Grant privileges

```sql
GRANT ALL PRIVILEGES ON DATABASE kombee_hackathon TO kombee_user;
```

### 5.4 Switch to the new database

```sql
\c kombee_hackathon
```

Now you have:
- database: `kombee_hackathon`
- user: `kombee_user`

## 6. Understand the Connection String

Applications usually connect using a database URL.

Format:

```text
postgresql://USERNAME:PASSWORD@HOST:PORT/DATABASE_NAME
```

Example for this project:

```text
postgresql://kombee_user:strong_password_here@localhost:5432/kombee_hackathon
```

Breakdown:
- `postgresql://` = database type
- `kombee_user` = username
- `strong_password_here` = password
- `localhost` = database is running on your machine
- `5432` = default PostgreSQL port
- `kombee_hackathon` = database name

## 7. Connect PostgreSQL to This Project

This project reads PostgreSQL settings from `.env`.

### 7.1 Open `.env`

Set this value:

```env
KOMBEE_RESTAURANT_DATABASE_URL=postgresql://kombee_user:strong_password_here@localhost:5432/kombee_hackathon
```

If you are using the default `postgres` user instead, it could look like this:

```env
KOMBEE_RESTAURANT_DATABASE_URL=postgresql://postgres:your_password@localhost:5432/kombee_hackathon
```

### 7.2 Install project dependencies

The project uses `psycopg` to connect to PostgreSQL.

Run:

```powershell
pip install -r requirements.txt
```

## 8. Create the Project Tables

This repo already contains a Python script that creates the required Restaurant Planner tables.

Run:

```powershell
python scripts\create_restaurant_schema.py
```

If you want to remove old tables and recreate them from scratch:

```powershell
python scripts\create_restaurant_schema.py --drop-existing
```

The script creates:
- `users`
- `products`
- `orders`
- `order_details`

## 9. Populate the Database with Data

This project includes a Python data generation script.

### 9.1 Smaller local dataset

Good for testing quickly:

```powershell
python scripts\generate_restaurant_data.py --users 10 --products 5000 --orders-per-user 250 --lookback-days 180 --reset
```

### 9.2 Hackathon-scale dataset

This matches the project requirement more closely:

```powershell
python scripts\generate_restaurant_data.py --users 10 --products 50000 --orders-per-user 2000 --lookback-days 180 --reset
```

Meaning of the flags:
- `--users 10` = create 10 restaurant users
- `--products 50000` = create 50,000 products
- `--orders-per-user 2000` = 2,000 orders for each user
- `--lookback-days 180` = spread order history over 180 days
- `--reset` = clear old data before inserting fresh data

## 10. Verify That Data Exists

Open `psql` and connect:

```powershell
psql -U kombee_user -h localhost -p 5432 kombee_hackathon
```

Then run:

```sql
\dt
SELECT COUNT(*) FROM users;
SELECT COUNT(*) FROM products;
SELECT COUNT(*) FROM orders;
SELECT COUNT(*) FROM order_details;
```

Check table structure:

```sql
\d users
\d products
\d orders
\d order_details
```

## 11. Start the Application with PostgreSQL

Once the database exists and has data:

```powershell
uvicorn app.main:app --reload
```

Open:
- Restaurant Planner UI: `http://127.0.0.1:8000/restaurant`
- API docs: `http://127.0.0.1:8000/docs`

What should happen:
- the Restaurant Planner page should show PostgreSQL status as ready
- users should load from the database
- you should be able to upload/paste menu text and generate a plan

## 12. CRUD Operations in PostgreSQL

CRUD means:
- Create
- Read
- Update
- Delete

These are the basic operations you will do in any database project.

### 12.1 Create

Insert a user:

```sql
INSERT INTO users (user_id, name, city)
VALUES (101, 'Restaurant Ops 101', 'Surat');
```

Insert a product:

```sql
INSERT INTO products (product_id, sku, name, category, unit, current_stock, reorder_level)
VALUES (900001, 'ING-900001', 'Tomato', 'ingredient', 'kg', 45.0, 10.0);
```

### 12.2 Read

Read all users:

```sql
SELECT * FROM users;
```

Read only ingredient products:

```sql
SELECT product_id, name, current_stock, reorder_level
FROM products
WHERE category = 'ingredient'
ORDER BY name;
```

Find recent orders:

```sql
SELECT order_id, user_id, ordered_at
FROM orders
ORDER BY ordered_at DESC
LIMIT 10;
```

### 12.3 Update

Update current stock for a product:

```sql
UPDATE products
SET current_stock = 52.5
WHERE name = 'Tomato';
```

Update city for a user:

```sql
UPDATE users
SET city = 'Ahmedabad'
WHERE user_id = 101;
```

### 12.4 Delete

Delete a user:

```sql
DELETE FROM users
WHERE user_id = 101;
```

Delete a product:

```sql
DELETE FROM products
WHERE product_id = 900001;
```

Be careful with `DELETE`.
Always check first with `SELECT` before deleting rows.

## 13. Useful Queries for Learning

### 13.1 Join multiple tables

This is how relational databases become useful.

```sql
SELECT
    o.order_id,
    u.name AS user_name,
    p.name AS product_name,
    od.quantity,
    o.ordered_at
FROM orders o
JOIN users u ON u.user_id = o.user_id
JOIN order_details od ON od.order_id = o.order_id
JOIN products p ON p.product_id = od.product_id
ORDER BY o.ordered_at DESC
LIMIT 20;
```

### 13.2 Find low-stock ingredients

```sql
SELECT name, current_stock, reorder_level
FROM products
WHERE category = 'ingredient'
  AND current_stock <= reorder_level
ORDER BY current_stock ASC;
```

### 13.3 Find total quantity ordered per ingredient

```sql
SELECT
    p.name,
    SUM(od.quantity) AS total_quantity
FROM order_details od
JOIN products p ON p.product_id = od.product_id
GROUP BY p.name
ORDER BY total_quantity DESC
LIMIT 20;
```

## 14. Best Practices for Database Structure

These practices will save you trouble later.

### 14.1 Use separate tables for separate concepts

Good:
- `users`
- `products`
- `orders`
- `order_details`

Bad:
- one giant table storing everything

### 14.2 Use primary keys and foreign keys

Examples:
- `users.user_id` is a primary key
- `orders.user_id` references `users.user_id`
- `order_details.order_id` references `orders.order_id`

This keeps relationships valid.

### 14.3 Use correct data types

Examples:
- `INTEGER` for ids
- `TEXT` for names
- `DOUBLE PRECISION` for stock/quantity
- `TIMESTAMPTZ` for time values

### 14.4 Avoid duplicate data

Do not repeat user names in every order row.
Instead:
- store user once in `users`
- reference the user through `user_id`

### 14.5 Add indexes for common queries

This repo already adds indexes for:
- `orders(user_id, ordered_at)`
- `order_details(order_id)`
- `products(name)`

Indexes help speed up queries.

### 14.6 Keep credentials out of code

Do this:
- store DB URL in `.env`
- never hardcode passwords in Python files

### 14.7 Start simple, then normalize only where useful

As a beginner, do not over-design.
Use a clear table structure first, then improve when you understand the data better.

## 15. Backup and Restore

Backups matter because databases hold real project state.

### 15.1 Backup using `pg_dump`

Create a backup folder first:

```powershell
New-Item -ItemType Directory -Force backups
```

Create a custom-format backup:

```powershell
pg_dump -U kombee_user -h localhost -p 5432 -d kombee_hackathon -F c -f backups\kombee_hackathon.backup
```

If you prefer plain SQL:

```powershell
pg_dump -U kombee_user -h localhost -p 5432 -d kombee_hackathon -F p -f backups\kombee_hackathon.sql
```

### 15.2 Restore from custom-format backup

First create the database again if needed:

```powershell
createdb -U postgres -h localhost -p 5432 kombee_hackathon_restored
```

Then restore:

```powershell
pg_restore -U postgres -h localhost -p 5432 -d kombee_hackathon_restored backups\kombee_hackathon.backup
```

### 15.3 Restore from plain SQL backup

```powershell
psql -U postgres -h localhost -p 5432 -d kombee_hackathon_restored -f backups\kombee_hackathon.sql
```

## 16. Common Beginner Problems and Fixes

### Problem: `psql` command not found

Cause:
- PostgreSQL `bin` folder is not in PATH

Fix:
- use SQL Shell from Start Menu
- or add PostgreSQL `bin` directory to PATH

### Problem: password authentication failed

Cause:
- wrong password
- wrong user

Fix:
- verify username and password
- try logging in with `postgres`
- reset the password if needed

### Problem: connection refused

Cause:
- PostgreSQL service is not running
- wrong host or port

Fix:
- start PostgreSQL service
- confirm port `5432`
- confirm database URL matches local setup

### Problem: app says schema is not ready

Fix:

```powershell
python scripts\create_restaurant_schema.py
```

### Problem: app loads but shows no users

Fix:

```powershell
python scripts\generate_restaurant_data.py --users 10 --products 5000 --orders-per-user 250 --lookback-days 180 --reset
```

## 17. Full Beginner Workflow for This Project

If you want the shortest path from zero to working app, follow this exact order:

1. Make sure PostgreSQL service is running.
2. Login with `psql` as `postgres`.
3. Create a user:

```sql
CREATE USER kombee_user WITH PASSWORD 'strong_password_here';
```

4. Create the database:

```sql
CREATE DATABASE kombee_hackathon OWNER kombee_user;
```

5. Set `.env`:

```env
KOMBEE_RESTAURANT_DATABASE_URL=postgresql://kombee_user:strong_password_here@localhost:5432/kombee_hackathon
```

6. Install dependencies:

```powershell
pip install -r requirements.txt
```

7. Create schema:

```powershell
python scripts\create_restaurant_schema.py
```

8. Generate data:

```powershell
python scripts\generate_restaurant_data.py --users 10 --products 5000 --orders-per-user 250 --lookback-days 180 --reset
```

9. Start the app:

```powershell
uvicorn app.main:app --reload
```

10. Open `http://127.0.0.1:8000/restaurant`.

## 18. What To Learn Next

Once you are comfortable with the basics, learn these next:
- `WHERE`, `ORDER BY`, `GROUP BY`
- `JOIN`
- transactions
- indexes
- migrations
- query optimization with `EXPLAIN`
- role-based permissions for production

## 19. Final Note

For this project, you do not need to master all of PostgreSQL before moving forward.
You only need to be able to:
- start PostgreSQL
- create a database and user
- set the connection string in `.env`
- create schema
- generate data
- run the app
- inspect rows with basic SQL

That is enough to get Restaurant Planner working end to end.
