# bwt-pattern-matching
exploring the **Burrows-Wheeler Transform (BWT)** and the **FM-Index**. I wanted to build an approximate string matching tool from scratch to really understand how these data structures work under the hood.

A fun, common misconception I cleared up while digging into this: the BWT algorithm itself doesn't actually compress data. It just restructures it (grouping similar characters together) so that *other* algorithms can compress it way more efficiently. 

Instead of compression, I’m using that restructured format here to do fast, space-efficient substring searches!\

## algorithm
I wrote a python script that takes a text and a pattern, and finds exact matches—as well as matches with an **edit distance of 1** (so it tolerates a single insertion, deletion, substitution, or transposition).

Here is the breakdown:
1. **The Setup:** Generates the BWT string and Suffix Array.
2. **Precomputation:** Builds the rank dictionary and occurrence matrix in `O(n)` time.
3. **The Search:** Uses a recursive backward search. I threw in some memoization to cache overlapping states in the recursion tree, which keeps the time complexity strictly bounded to `O(m^2 * |Σ|)` instead of blowing up exponentially.

### command (simple as that)
```bash
python bwt.py text.txt pattern.txt
