# Blogzo

Blogzo is a complete beginner-friendly blog built with Flask and SQLite. It demonstrates how a small web application handles requests, renders HTML templates, and stores dynamic content in a database.

## Features

- Home page with recent posts
- Search across titles, excerpts, and post content
- Create, read, edit, and delete blog posts
- Automatic excerpts when a custom excerpt is not provided
- SQLite database created automatically on first run
- Sample posts included on the first launch
- Responsive layout and custom 404 page
- Automated tests for the main workflows

## Run the project

1. Create a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

2. Install Flask:

   ```powershell
   python -m pip install -r requirements.txt
   ```

3. Start the development server:

   ```powershell
   python -m flask --app app run --debug
   ```

4. Open `http://127.0.0.1:5000` in a browser.

The SQLite database is created inside the `instance` folder automatically the first time the app starts.

## Reset the database

To clear all posts and start with an empty database:

```powershell
python -m flask --app app init-db
```

To reset the database and add the two sample posts again:

```powershell
python -m flask --app app init-db --with-sample-data
```

## Run the tests

Install the development dependencies and run pytest:

```powershell
python -m pip install -r requirements-dev.txt
python -m pytest
```

## Project structure

```text
.
|-- app.py                 # Flask application, routes, and database helpers
|-- schema.sql             # SQLite table definition
|-- static/
|   `-- style.css          # Site styling
|-- templates/
|   |-- base.html          # Shared page layout
|   |-- index.html         # Home page and search results
|   |-- post_detail.html   # Single post page
|   |-- post_form.html     # Create and edit form
|   |-- about.html         # About page
|   `-- 404.html           # Custom not-found page
|-- tests/
|   `-- test_app.py        # Main workflow tests
|-- requirements.txt
`-- requirements-dev.txt
```

## Ideas for the next version

- User sign-up and login
- Comments
- Categories and tags
- Markdown post formatting
- Image uploads
- Pagination
