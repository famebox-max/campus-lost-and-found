# Campus Lost and Found

A student web app for lost and found items, built with Flask and MySQL.

## Tools needed
- Python 3
- Git

## Setup

1. Download the project:

        git clone https://github.com/famebox-max/campus-lost-and-found.git
        cd campus-lost-and-found

2. Create the virtual environment (use `python` on Windows):

        python3 -m venv venv

3. Turn it on:

        source venv/bin/activate     # Mac/Linux
        venv\Scripts\activate        # Windows

4. Install the packages:

        pip install -r requirements.txt

5. Copy `.env.example` to `.env` and fill it in. Never commit `.env`.

        cp .env.example .env         # Mac/Linux
        copy .env.example .env       # Windows

6. Run the app:

        flask --app app run --debug

7. Open http://127.0.0.1:5000

## Database setup (do this before running the app)

You need MySQL installed and running.

1. Create the table and sample items (run each file once):

        sudo mysql < schema.sql
        sudo mysql < sample_data.sql

   On Windows, open each file in MySQL Workbench and click the lightning button.

2. Create a database user for the app, with your own password:

        CREATE USER 'lostfound'@'localhost' IDENTIFIED BY 'your-password';
        GRANT ALL PRIVILEGES ON lost_and_found.* TO 'lostfound'@'localhost';

3. In `.env`, set `DB_USER=lostfound` and `DB_PASSWORD` to that password.

4. Test the connection:

        python -c "from db import get_connection; get_connection().close(); print('OK')"
