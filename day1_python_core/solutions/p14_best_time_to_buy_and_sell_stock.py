"""P14 - Best Time to Buy and Sell Stock  [Easy]  - SOLUTION

Based on LeetCode 121: https://leetcode.com/problems/best-time-to-buy-and-sell-stock/

prices[i] is a stock's price on day i. Buy on one day and sell on a LATER
day. Return the maximum profit, or 0 if no profit is possible.

Examples:
    max_profit([7, 1, 5, 3, 6, 4]) -> 5   (buy at 1, sell at 6)
    max_profit([7, 6, 4, 3, 1])    -> 0

Aim for one pass: track the lowest price so far and the best profit so far.

Concepts: running minimum / maximum, single-pass thinking.

Run the tests:
    uv run pytest day1_python_core/solutions/p14_best_time_to_buy_and_sell_stock.py
"""


def max_profit(prices: list[int]) -> int:
    lowest = float("inf")  # bigger than any price
    best = 0
    for price in prices:
        if price < lowest:
            lowest = price
        elif price - lowest > best:
            best = price - lowest
    return best


# --- Tests: don't edit below this line ---------------------------------------


def test_examples():
    assert max_profit([7, 1, 5, 3, 6, 4]) == 5
    assert max_profit([7, 6, 4, 3, 1]) == 0


def test_more():
    assert max_profit([2, 4, 1]) == 2  # the low after the peak doesn't help
    assert max_profit([3, 2, 6, 5, 0, 3]) == 4
    assert max_profit([5]) == 0
