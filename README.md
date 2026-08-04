# High-Performance Limit Order Book (LOB) Matching Engine

## Overview
This repository contains a low-latency Limit Order Book (LOB) matching engine written in Python. It is designed to model real-world financial exchange microstructures, processing continuous streams of market and limit orders while enforcing strict Price-Time Priority (FIFO). 

The engine elegantly handles complex execution logic, including partial fills, spread-crossing, and dynamic queue management for sweeping large block orders.

## Algorithmic Architecture & Data Structures
To bypass the $O(n)$ time complexity bottlenecks associated with standard array traversal, this engine utilizes a custom hybrid data structure to optimize order routing and memory management:

* **Doubly Linked Lists (The Order Queue):** Orders at a specific price level are structured as nodes in a doubly linked list. This allows for instantaneous, absolute $O(1)$ insertion and removal of orders from the middle of the queue without shifting other elements.
* **Hash Maps (The Order Dictionary):** Every unique `Order_ID` is mapped directly to its Order object in memory using Python dictionaries. 
* **The Result:** By combining these two structures, the engine achieves $O(1)$ time complexity for order cancellations, allowing it to locate and rip a canceled order out of the market instantaneously, regardless of the book's depth.

## Features
* **Microstructure Optimization:** Separates resting liquidity (makers) from aggressive orders (takers).
* **Spread-Crossing Logic:** Automatically matches incoming orders against the best available opposite-side liquidity.
* **Algorithmic Benchmarking:** Includes a built-in testing suite to measure latency and prove time complexity at scale.

## Usage & Benchmarking
The engine includes a benchmarking function that generates a synthetic stream of randomized orders, forces price collisions, and measures operational latency down to the microsecond.

To run the benchmark:
```bash
python Limit_Order_Book_Engine.py
