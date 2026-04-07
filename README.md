# Stock Correlation Heatmaps

This is a quick Python script that pulls the last 3 months of daily prices for a select amount of popular retail stocks (like TSLA, AAPL, NVDA, GME, etc.) and figures out how closely they move together. It spits out a few cool heatmaps so you can visually spot market trends and sympathetic movers.
Why it's built this way

Pulling bulk data from Yahoo Finance can be super buggy. If it fails to download just one stock (like if it gets delisted or halted), normal scripts will completely crash or wipe out your dataset.

This script is built to be bulletproof. It downloads the stocks one by one, automatically throws out any that are broken or missing data, and only runs the math on the survivors.
What you need to run it

Make sure you have Python installed, then grab the required libraries with the following command:

```pip install -r requirements.txt```

to run:

```python3 main.py```