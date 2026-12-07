# Week9 Homework

By Deng Yufan without AI.

## Prob 3 (P422 T16)

Consider a flow graph: $V=\{S, T, A_i, P_i\}$, where $A_i$ represent a advertiser, $P_i$ represent a user. We connect $(S, A_i, r_i)$, $(A_i, P_j, \infty)$ for $X_i \cap U_j \ne \varnothing$, and $(P_i, T, 1)$. We claim the max flow = $\sum r_i$ iff valid solution exists.

Suppose there is a valid solution, that every user has a advertisement, and advertisement $i$ has at least $r_i$ user. Then for user $P_j$ and their advertisement $A_i$, we pick a flow $S \rarr A_i \rarr P_j \rarr T$ with weight 1 if possible. Here, possible is $(S, A_i)$ still has capacity to flow. The $(A_i, P_j)$ edge must has capacicy since $(A_i, P_j, \infty)$ exists iff $P_j$ can see advertise $A_i$; and capacity for all $(P_j, T)$ is 1 so this edge must be able. After considering all users, every $(S, A_i)$ will flow at least $r_i$ times, so we reach a max flow $\sum r_i$.

If the max flow is $\sum r_i$, then we pick a integer flow, the usage of $(A_i, P_j)$ is 0 or 1. For every $P_j$, there is at most 1 $A_i$ that usage of $(A_i, P_j)$ is 1. We let $P_j$ align $A_i$ if such $A_i$ exists, otherwise we don't give $P_j$ a advertisement. Since the max flow is $\sum r_i$, and out degree for $S$ is only $\sum r_i$, every edge for $S$ need to be fully used, that is every $A_i$ has exactly $r_i$ users.

The only if part gives a contruct of solution. The time complexity is $O((n+m)^2nm)$ using Dinic.

## Prob 4 (P428 T23)

We first run max flow on $G$. Then we dfs on residual network from $S$. Let $L$ be the reached set. Then we dfs on residual network from $T$. Let $R$ be the reached set. We claim that node in $L$ is upstream, node in $R$ is downstream, and other node is central. This takes $O(T+n+m)$, where $T$ is complexity of flow. So $O(T+n+m)=O(T)$.

$L$ and $R$ is symmetric, so we only prove $o \in L$ iff $o$ is upstream. We have max flow = current flow $= \sum_{x \in L, y \notin L} f(x, y)-f(y, x)$, and $f(x, y) = c(x, y)$, $f(y, x) = 0$ (otherwise $y$ can be reached by $x$, thus $y \in L$). So $(L, V \setminus L)$ is a minimum cut. Thus if $o$ is upstream, then $o$ must in $L$.

Suppose $o \in L$, and exists a minimum cut $(A, B)$ that $o \in B$. Then max flow = current flow $= \sum_{x \in A, y \in B} f(x, y) - f(y, x)$. And there exists $x \in A, y \in B$ that $f(x, y) < c(x, y)$ or $f(y, x) > 0$ (otherwise $S$ can't reach any vertex in $B$, so $S$ can't reach $o$), that is $f(x, y) - f(y, x) < c(x, y)$. So max flow $=\sum_{x \in A, y \in B} f(x, y) - f(y, x) < \sum_{x \in A, y \in B} c(x, y) = cut(A, B)$. But $(A, B)$ is minimum cut, contradiction.

## Prob 5 (P429 T24)

We check if there is a central node by Prob 4. We claim that exists central node iff minimum cut is not unique. Since check this is $O(T)$ where $T$ is max flow time, we have $T=O(n^2m)$ if using Dinic, so is polynomial time.

If there is minimum cut $(A, B)$ and $(C, D)$, that $A \ne C$. Suppose that there is a $x$ that $x \in A$ but $x \notin C$ (if no, then $A \subsetneq C$, and we swap $(A, B)$ and $(C, D)$), then $x$ is central.

If $x$ is central, then by definition there are at least 2 minimum cut.

## Prob 6 (P435 T33)

The statement is true.

Consider $S=x$, $T=y$, and the directed graph is a network with all weight is 1. Obviously maxflow $\ge k$, since there exists $k$ edge disjoint paths from $x$ to $y$. Then for all $(A, B)$ that $x \in A$, $y \in B$, $cut(A, B) \ge k$.

We have $cut(A, B)=\sum_{i \in A, j \in B} [(i, j) \in E]=\sum_{i \in A} [(i, j) \in E] - \sum_{i, j \in A} [(i, j) \in E]=\sum_{j \in A} [(i, j) \in E] - \sum_{i, j \in A} [(i, j) \in E]=\sum_{i \in B, j \in A} [(i, j) \in E]=cut(B, A)$. So $cut(B, A) \ge k$.

Now consider $S=y$, $T=x$, then for all cut $y \in A$, $x \in B$, we have $cut(A, B) \ge k$. So max flow $\ge k$, that is there exists $k$ edge disjoint paths from $y$ to $x$.

## Prob 7

We prove VERTEXCOVER $\le_P$ $\alpha$-VERTEXCOVER, then $\alpha$-VERTEXCOVER is NPC (NP is obviously), proving the statement.

For a instance of vertex cover, we copy the graph $\lfloor \alpha \rfloor+1$ times, and we run $\alpha$-VERTEXCOVER. Let the optimal #chosen vertex of the original instance is $OPT$, then the algo will give a solution for the copied graph with #chosen vertex $\le (\lfloor \alpha \rfloor +1)OPT+\alpha$. If for every copy of original graph, #chosen vertex is strictly more than OPT, then we have #chosen vertex $\ge (\lfloor a \rfloor+1)(OPT+1) > (\lfloor \alpha \rfloor +1)OPT+\alpha$, contradiction. So there must be a optimal copy. We can iterate all copies, and choose a optimal (least chosen vertex) one, this one is actually a optimal solution.

The reduction complexity is $O(\alpha n)=O(n)$.

## Prob 8

First, suppose all centres are in $[0, 2]^2$. We have two circle not overlap is equivalent to distance of two centres must more than 2. We prove that $OPT \le 4$. Divide the square into 4 squares with edge=1, then every small square has diagonal length $\sqrt 2<2$, then there are at most 1 point in the small square, thus at most 4 points. So we use $O(n^4)$ iteration to check whether there is 4 points that distance more than 2, and use $O(n^3)$ to check 3 points and so on. This takes $O(n^4)$ in total, so is polynomial.

For general case, divide the plane into multiple 2-side-length square, use $(i, j)=[2i, 2i+2] \times [2j, 2j+2]$ to represent a specific square. Consider $S_{o_1, o_2}=\{(2i+o_1, 2j+o_2) \mid i, j \in \Z\}$, and we pick optimal solution for all square in $S_{\cdot, \cdot}$, called $W_{o_1, o_2}$. Since we never pick adjacent squares, so every pair of points has distance more than 2.

Since OPT is no more than sum of every square's optimal solution, we have $OPT \le \sum_{o_1, o_2} W_{o_1, o_2} \le 4\max_{o_1, o_2}W_{o_1, o_2}$. So pick the optimal solution in $W_{\cdot, \cdot}$ gives a 4x approximate.

## Prob 9

a. For every vertex, we allocate it to $S$ or $\overline S$ with both 1/2 iid. Then one edge is across the cut if the two endpoint in different set, with probability 1/2. So the expect value is $\frac{1}{2}\sum_{e} w_e \ge \frac{1}{2}OPT$.

b. Before $i$-th vertex is inserted, let the set of vertex that already in $S$ be $S_i$, and already in $\overline S$ be $\overline S_i$. The algorithm gives a cut with weight $\sum_i \max(W(v_i, S_i), W(v_i, \overline S_i))$, where $W(v, S)$ represent $\sum_{i \in S} w_{v, i}$. We have $\sum_i \max(W(v_i, S_i), W(v_i, \overline S_i)) \ge \frac{1}{2}\sum_i W(v_i, S_i \cup \overline S_i)=\frac{1}{2}\sum_e w_e \ge \frac{1}{2}OPT$.
