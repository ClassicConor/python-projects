# Subject tracker

A terminal program for keeping track of students, subjects and modules in a MySQL database. You can show, add, edit and delete each of them.

## Running it

You need MySQL running on your computer, with the user `root`.

```bash
pip install mysql-connector-python python-dotenv
cp .env.example .env
```

Put your MySQL password in `.env`, then run these in order:

```bash
python3 create_tables.py
python3 fill_tables.py
python3 main.py
```

**Careful:** `create_tables.py` deletes the `subjectStudentDB` database if it already exists, then makes a new one. `fill_tables.py` replaces what's in the tables with example data.

Deleting a subject also deletes every student who takes it.

## What's missing

The database has a table for students' marks in each module, but the menus don't use it yet.
