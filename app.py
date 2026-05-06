import requests
from flask import Flask, render_template, request, jsonify
import pandas as pd
import plotly.graph_objects as go

app = Flask(__name__)

# Alpha Vantage API key (replace with your actual API key)
API_KEY = 'JTDVBNR3MB6N2XHC'

# Base URL for Alpha Vantage API
ALPHA_VANTAGE_URL = 'https://www.alphavantage.co/query'

# Function to fetch real-time stock data
def get_stock_data(symbol):
    params = {
        'function': 'TIME_SERIES_DAILY',
        'symbol': symbol,
        'apikey': API_KEY
    }
    response = requests.get(ALPHA_VANTAGE_URL, params=params)
    data = response.json()

    # Handle API errors and missing data
    if 'Error Message' in data:
        print(f"Error: Invalid stock symbol '{symbol}'.")
        return None
    if 'Note' in data:
        print("Error: API rate limit exceeded. Try again later.")
        return None
    if 'Time Series (Daily)' not in data:
        print(f"Error: No data available for '{symbol}'.")
        return None

    # Extract stock data
    time_series = data['Time Series (Daily)']
    stock_data = []

    for date, stats in time_series.items():
        stock_data.append({
            'Date': date,
            'Open': float(stats['1. open']),
            'High': float(stats['2. high']),
            'Low': float(stats['3. low']),
            'Close': float(stats['4. close']),
            'Volume': int(stats['5. volume']),
        })

    return sorted(stock_data, key=lambda x: x['Date'])

# Function to generate a Plotly candlestick chart
def generate_candlestick_chart(stock_data, stock_symbol):
    df = pd.DataFrame(stock_data)

    # Convert dates to datetime objects for better handling
    df['Date'] = pd.to_datetime(df['Date'])

    fig = go.Figure(data=[go.Candlestick(
        x=df['Date'],
        open=df['Open'],
        high=df['High'],
        low=df['Low'],
        close=df['Close'],
        increasing_line_color='green',
        decreasing_line_color='red',
    )])

    fig.update_layout(
        title=f'{stock_symbol} Stock Price (Candlestick)',
        xaxis_title='Date',
        yaxis_title='Price (USD)',
        template='plotly_dark',
        xaxis_rangeslider_visible=False,
    )

    return fig.to_html(full_html=False)

# Function to fetch NSE indices (mock data)
def get_nse_indices():
    return [
        {'name': 'NIFTY 50', 'value': '18,200', 'change': '+150'},
        {'name': 'NIFTY BANK', 'value': '42,500', 'change': '+200'},
        {'name': 'NIFTY IT', 'value': '28,400', 'change': '-100'}
    ]

# Function to fetch market highlights (mock data)
def get_market_highlights():
    return {
        'top_gainers': [
            {'symbol': 'TCS', 'price': '3,450', 'change': '+2.5%'},
            {'symbol': 'INFY', 'price': '1,550', 'change': '+1.8%'}
        ],
        'top_losers': [
            {'symbol': 'HDFCBANK', 'price': '1,620', 'change': '-1.2%'},
            {'symbol': 'RELIANCE', 'price': '2,450', 'change': '-0.8%'}
        ],
        'most_active': [
            {'symbol': 'SBIN', 'volume': '50M'},
            {'symbol': 'ICICIBANK', 'volume': '40M'}
        ]
    }

@app.route('/')
def index():
    indices = get_nse_indices()
    highlights = get_market_highlights()
    return render_template('index.html', indices=indices, highlights=highlights)

@app.route('/search', methods=['POST'])
def search():
    stock_symbol = request.form.get('symbol').upper()
    stock_data = get_stock_data(stock_symbol)

    if stock_data:
        chart_html = generate_candlestick_chart(stock_data, stock_symbol)
        indices = get_nse_indices()
        highlights = get_market_highlights()
        return render_template(
            'index.html', 
            chart_html=chart_html, 
            stock_symbol=stock_symbol, 
            indices=indices, 
            highlights=highlights
        )
    else:
        indices = get_nse_indices()
        highlights = get_market_highlights()
        return render_template(
            'index.html', 
            error=f"No data found for symbol: {stock_symbol}", 
            indices=indices, 
            highlights=highlights
        )

if __name__ == '__main__':
    app.run(debug=True)
