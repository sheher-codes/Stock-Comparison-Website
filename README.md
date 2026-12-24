# StockAtlas – Stock Comparison Website
StockAtlas is an interactive stock market dashboard for comparing
Indian and international stocks using Yahoo Finance data.

## Features
- Compare up to five stocks
- Explore historical stock performance
- View price, market cap, P/E ratio, EPS and volume
- Switch between historical time periods
- View currency conversions
- Newsletter form UI with validation

## Technologies Used
- HTML
- CSS and JavaScript embedded in HTML
- Python and Flask
- Yahoo Finance (yfinance)
- Chart.js

## How to Run Locally

### 1. Install Python
Install Python 3 from https://www.python.org/downloads/.
On Windows, select "Add Python to PATH" during installation.

### 2. Download the Project
Click Code → Download ZIP on GitHub and extract the folder.
Open the extracted project folder in VS Code.

### 3. Install Dependencies
Open the VS Code terminal in the main project folder and run:
```bash
python -m pip install -r requirements.txt
```
### 4. Start the Flask Backend
```bash
python backend/harness_app.py
Keep the terminal running.

### 5. Open the Dashboard
Open http://localhost:5000/ in your browser.
Select stocks and click Compare to load market data.

## Data Source
The backend uses yfinance to retrieve data from Yahoo Finance.
An internet connection is required. Data availability and
updates depend on Yahoo Finance.

## Project Notes
- The newsletter form is a UI demo and does not save messages.
- The Flask backend must be running for stock data to load.
- This project is for learning and analysis, not investment advice.

### 5 . Screenshorts

### Dashboard
<img width="1889" height="887" alt="image" src="https://github.com/user-attachments/assets/b83667ae-36d5-47a6-8a97-c688d581719f" />


### Stock Comparison
<img width="1885" height="914" alt="image" src="https://github.com/user-attachments/assets/cace43ac-15ef-43a7-9c49-05f87b6333ce" />

