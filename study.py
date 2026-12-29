"""Measure how delayed moving-average signals respond to turnover costs on the supplied emerging-market bars."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent
import csv
from statistics import mean


def replay(prices, fee, fast=20, slow=50):
    if len(prices) <= 101 or min(prices)<=0 or not 0 < fast < slow:
        raise ValueError("Invalid history or windows")
    wealth = high = 1.0
    position = fills = held = 0
    worst = 0.0
    for i in range(100, len(prices)-1):
        target = int(mean(prices[i-fast:i]) > mean(prices[i-slow:i]))
        if target != position:
            wealth *= 1-fee
            fills += 1
        position = target
        held += position
        if position:
            wealth *= prices[i+1]/prices[i]
        if i == len(prices)-2 and position:
            wealth *= 1-fee
            fills += 1
        high = max(high, wealth)
        worst = min(worst,wealth/high-1)
    benchmark = prices[-1]/prices[100]-1
    return [100*(wealth-1),100*benchmark,100*(wealth-1-benchmark),100*worst,
            fills,100*held/(len(prices)-100-1)]



def analyze():
    with (ROOT/'Starter_Code/Resources/emerging_markets_ohlcv.csv').open() as f:
        v=[float(r['close']) for r in csv.DictReader(f)]
    return [[f"{a} / {b}",*replay(v,.001,a,b)] for a in (5,10,20) for b in (30,50,100)]


if __name__ == "__main__":
    from report import publish
    publish(analyze())
