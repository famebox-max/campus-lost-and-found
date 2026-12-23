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
