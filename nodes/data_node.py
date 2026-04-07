import yfinance as yf, pandas as pd, ta

import config
from state import TradingState


def _native_float(value, digits: int | None = None) -> float:
    value = float(value)
    return round(value, digits) if digits is not None else value


def _native_list(series: pd.Series) -> list:
    return [float(v) if pd.notna(v) else None for v in series.tolist()]


def market_data_node(state: TradingState) -> dict:
    ticker = state['ticker'].strip().upper()
    df = yf.download(
        ticker,
        period=config.DATA_PERIOD,
        interval=config.DATA_INTERVAL,
        progress=False,
    )
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df.dropna(inplace=True)
    if df.empty:
        raise ValueError(f'No market data returned for ticker: {ticker}')

    c = df['Close']
    if isinstance(c, pd.DataFrame):
        if c.shape[1] != 1:
            raise ValueError(f'Expected a single Close series for {ticker}, got shape {c.shape}')
        c = c.iloc[:, 0]
    if c.empty:
        raise ValueError(f'No close price data returned for ticker: {ticker}')


    indicators = {
        'rsi_14':      _native_float(ta.momentum.RSIIndicator(c, 14).rsi().iloc[-1], 2),
        'rsi_9':       _native_float(ta.momentum.RSIIndicator(c, 9).rsi().iloc[-1], 2),
        'macd_diff':   _native_float(ta.trend.MACD(c).macd_diff().iloc[-1], 4),
        'macd_signal': _native_float(ta.trend.MACD(c).macd_signal().iloc[-1], 4),
        'sma_20':      _native_float(c.rolling(20).mean().iloc[-1], 2),
        'sma_50':      _native_float(c.rolling(50).mean().iloc[-1], 2),
        'sma_200':     _native_float(c.rolling(200).mean().iloc[-1], 2),
        'bb_upper':    _native_float(ta.volatility.BollingerBands(c).bollinger_hband().iloc[-1], 2),
        'bb_lower':    _native_float(ta.volatility.BollingerBands(c).bollinger_lband().iloc[-1], 2),
        'atr_14':      _native_float(ta.volatility.AverageTrueRange(df['High'], df['Low'], c, 14).average_true_range().iloc[-1], 2),
        'momentum_10': _native_float(c.iloc[-1] - c.iloc[-10], 2),
        'volume_ratio': _native_float(df['Volume'].iloc[-1] / df['Volume'].rolling(20).mean().iloc[-1], 2),
        'close':       _native_float(c.iloc[-1], 2),
        'prev_close':  _native_float(c.iloc[-2], 2),
        'high_52w':    _native_float(c.rolling(252).max().iloc[-1], 2),
        'low_52w':     _native_float(c.rolling(252).min().iloc[-1], 2),
    }


    market_data = {
        'close':  _native_list(c),
        'open':   _native_list(df['Open']),
        'high':   _native_list(df['High']),
        'low':    _native_list(df['Low']),
        'volume': _native_list(df['Volume']),
        'dates':  [str(d.date()) for d in df.index],
    }
    return {'market_data': market_data, 'indicators': indicators}
