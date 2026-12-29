# Price Monitor (sample)

A small Python automation tool that watches product prices on a schedule,
keeps a history, and sends a Telegram alert when a price drops below your
target — with a floor price so automated repricing never goes below your
minimum margin.

## Features
- Watch list in a simple JSON config (URL, target price, floor price)
- Scheduled checks with polite rate limiting
- Price history in SQLite + CSV export
- Telegram alert on drop, with old/new price and link

## Run it
pip install -r requirements.txt
cp config.example.json config.json
python monitor.py --once
python monitor.py

## Stack
Python 3.11+, requests, BeautifulSoup, SQLite.
