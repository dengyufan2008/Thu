# Week3 Homework

By Deng Yufan.

## Prob 1

### Part A

a. Offset = 5bit, so block size is 2^5=32 byte=8 word.

b. Index = 8bit, so #set is 2^8=256. Every set has 4 block, so total 1024 entries.

c. A entry need 32 bytes for data, 1 bit for dirty, 1 bit for valid, 19 bit for tag, total 277 bit with 256 bit for data. So ratio is 277/256 $\approx$ 1.08.

### Part B

$\space$ | Hit Time | Miss Rate | Miss penalty
:---: | :---: | :---: | :---:
Double the associativity | Increase, since need to check more blocks | Decrease, since reduce conflict miss | No effect, since time of fetch one block unchanged
Halving the block size | No effect, since check only rely on tags | Increase, since capacity reduced | Decrease, since fetch less bits
Doubling the number of sets | Decrease, since associativity halved | Increase, since more conflict miss | No effect, since still need to fetch a block
Adding prefetching in order to predict future cache accesses based on an observed stream | No effect, since prefetching is independent to accessing cache | Decrease, since take advantage of locality | No effect, since only fetch a block

## Prob 2

a. Read a block: 20 + 4 = 24 cycle.

Instruction miss: 5% * 24 = 1.2 CPI.

Data miss: (27%+13%) * 8% * 24 = 0.768 CPI.

Total: 2 + 1.2 + 0.768 = 3.968 CPI.

Slowdown: 2 / 3.968 $\approx$ 0.504x.

b. Write a block: 20 + 1 = 21 cycle.

Instruction miss: 1.2 CPI.

Read miss: 27% * 8% * 24 = 0.5184 CPI.

Write miss: 13% * 21 = 2.73 CPI.

Total: 2 + 1.2 + 0.5184 + 2.73 = 6.4484.

Slowdown: 3.968 / 6.4484 $\approx$ 0.615x.

c. Write miss: 13% * (20% * 21 + 80% * 1) = 0.65.

Total: 2 + 1.2 + 0.5184 + 0.65 = 4.3684.

Speedup: 6.4484 / 4.3684 $\approx$ 1.476x.

## Prob 3

a. L1 time: 1 cycle = 1/5G s = 0.2ns.

L2 time: 25ns + 15% * (80ns + 65% * 80ns) = 44.8ns.

Total: 0.2ns + 11% * 44.8ns = 5.128ns.

b. Write hit: 0.2ns.

Write miss panalty: 44.8ns.

Total: 0.2ns + 11% * 44.8ns = 5.128ns.

c. 0.2ns + 6% * 44.8ns = 2.888ns.

d. Extra Instruction: 2.888ns - 1 cycle = 13.44 cycle.

Extra Read: 5.128ns - 1 cycle = 24.64 cycle.

Extra Write: also 24.64 cycle.

Total: 1.3 + 13.44 + 24.64 * (20% + 12%) = 22.6248 CPI.

e. 22.6248 cycle/instr * 0.2 ns/cycle * 20M instr = 90.4992ms = 90499200ns.

## Prob 4

a. Since he repeatly access the array 1000 times, the compulsory miss will be divided by 1000 and become small, compared to AMAT.

b. If ``ARRAY_SIZE`` ints can all be in cache (i.e. cache size $\ge$ ARRAY_SIZE * 4Byte), then every access is a hit, get ~10ns AMAT.

If can't all be in cache, then at least half of element can't be in cache (since cache size is power of 2), then AMAT will be at least 500ns.

So we find the last time AMAT is around 10ns, cache size is ARRAY_SIZE * 4Byte.

c. Since using LRU, and ARRAY_SIZE is more than cache size, so every time access a block different with last access, it will be a miss. So the miss rate is 1/W if a block has W int. The AMAT will be L1 access time + Main memory time/W.

d. The two element has the same index for caching, then every access will be a conflict miss, AMAT is ~1000ns.

e. The two element still has the same index. But since a set has at least 2 block, the two block will both in cache. So when stable, every access is hit, AMAT is ~10ns.

f. Suppose ARRAY_SIZE = 64 * 1024 (4 times of cache size), STEP_SIZE = 16 * 1024 (1 times of cache size).

If 2-way associative, then every access will be a conflict miss when stable, AMAT is ~1000ns.

If 4-way associative, every access will hit when stable, AMAT is ~10ns.
