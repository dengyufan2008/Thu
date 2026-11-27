# Week8 Homework

By Deng Yufan without AI.

## Prob 5

a. Suppose before a iteration, shortest path for $s$ to $v$ is of length $m$. After iteration, shortest path is $a_0=s, a_1, \cdots, a_n=v$, and $n<m$.

Pick arbitary $(a_i, a_{i-1})$ that is passed by the augmenting path (such edge must exist, otherwise before iteration the shortest path is also $a_0-a_1-\cdots-a_n$). Say the augmenting path is $s-a_i-a_{i-1}-t$.

Then before the iteration, the dis between $s$ and $a_i$ must no more than $i-2$, otherwise $s-a_1-a_2-\cdots-a_{i-1}-t$ is shorter.

Then before the iteration, the path $s-a_i-a_{i+1}-\cdots-v$ is of length no more than $(i-2)+(n-i)=n-2<m$. But the shortest path is of length $m$, contradiction.

b. Suppose $(u, v)$ is critical during one iteration, then $(u, v)$ will disapear in the residual graph. If $(u, v)$ want to be critical again, there must be another augmenting path through $(v, u)$ between the two critical time.

Let $d$ be dis between $s$ and $u$ during the first critical time, then dis between $s$ and $v$ is $d+1$. When there is another augmenting path through $(v, u)$, we have dis between $s$ and $v$ this time is no less than $d+1$, since dis is monotone, thus dis between $s$ and $u$ is no less than $d+2$. So when $(u, v)$ become critical again, dis between $s$ and $u$ increased at least 2.

Since dis cant exceed $n-1$, $(u, v)$ can be critical at most $|V|/2$ times.

## Prob 6

a. Suppose a bipartite graph $(U, V, E)$, where $U=\{u_1, u_2, \cdots, u_n\}$, $V=\{v_1, v_2, \cdots, v_{n'}\}$, and max matching is size $m$, $M=\{(u_1, v_1), \cdots, (u_m, v_m)\}$ is a max matching.

We give every edge a dirction. For all matching edge is from $V$ to $U$, and non-matching edge is from $U$ to $V$. Then let $S=\bigcup_{i=m+1}^n \{x \text{ is reachable from } u_i \text{ on the directed graph}\}$. We claim that the minimum vertex cover is $(U \cap \overline S) \cup (V \cap S)$ with size exactly $m$, where $\overline S$ is complement of $S$.

We first prove such set is a vertex cover. That is to prove no edge from $U \cap S$ to $V \cap \overline S$. If there exists such edge $(x, y)$, $x$ is reachable from $u_i$, then $y$ is reachable from $u_i$ and thus $y \in S$. Contradiction.

Then we show such set has size no more than $m$. Firstly, if $u_i \in \overline S$, then $i \le m$, otherwise $u_i$ is reachable from $u_i$ and $u_i \in S$. Secondly, if $v_j \in S$, then $j \le m$, otherwise since $v_j$ is reachable from $u_i$ that $i > m$, and $u_i-v_*-\cdots-u_*-v_j$ is a augmenting path, since only non-matching edge is from $U$ to $V$, and only matching edge is from $V$ to $U$. So we have a $m+1$-matching, contradiction. Thirdly, if $u_i \in \overline S$ and $v_j \in S$, then $i \ne j$, otherwise since $v_j$ is reachable from $u_k$, $u_i$ is also reachable from $u_k$, by edge $(v_j, u_i)$. So for $1 \le i \le m$, only one of $u_i$ and $v_i$ can be in the specific vertex cover, thus the size is no more than $m$.

Lastly, we show a vertex cover must has size no less than $m$. Since we must choose one of $u_i$ and $v_i$ for $1 \le i \le m$, to make edge $(u_i, v_i)$ covered.

This completes the proof.

b. We prove $(U \cap S) \cup (V \cap \overline S)$ is maximum independent set with size $n+n'-m$.

First we prove it is a independent set. That is to prove for $u_i \in S$ and $v_j \in \overline S$, there is no edge $(u_i, v_j)$. Since we already know exactly one of $u_i$ and $v_i$ apprear in $(U \cap \overline S) \cup (V \cap S)$ for $1 \le i \le m$, $u_i$ and $v_j$ cannot be connected with a matching edge. If they are connected by a non-mathcing edge, we know $u_i$ is reachable by $u_k$, then $v_j$ is reachable by $u_k$, contradiction to $v_j \in \overline S$.

Then we know $(U \cap S) \cup (V \cap \overline S) = \overline{(U \cap \overline S) \cup (V \cap S)}$, so the size is $n+n'-m$.

And we know size of a independent set cannot be more than $n+n'-m$, since we can only pick one of $u_i$ and $v_i$ for $1 \le i \le m$. This completes the proof.

## Prob 7

Induction on $b$. When $b=0$, the statement is obviously true. Now we assume $b$ and prove $b+1$.

For a $b+1$-regular graph, let $S$ be a subset of left vertexs, we must have $\sum_{i \in S} d_i \le \sum_{i \in N(S)} d_i$, where $d_i$ is degree of $i$, which is always $b+1$. This is because every edge that has a endpoint in $S$ must has another endpoint in $N(S)$.

So $(b+1)|S| \le (b+1)|N(S)|$, thus $|N(S)|\ge|S|$. So there exists a perfect matching in the graph. Let the set of matching edge is $M$. Then consider $G'=(U, V, E \setminus M)$, $G'$ is $b$-regular graph. So $G'$ can be decomposed by $b$ perfect matching, and $G$ can be decomposed by $b+1$ perfect matching.

## Prob 8

a. Consider bipartite graph $G=(U, V, E)$, where $U=\{u_1, \cdots, u_n\}$, $V=\{v_1, \cdots, v_n\}$, $E=\{(u_i, v_j) \mid M_{ij}=1\}$. Then $G$ is $l$-regular, and can be decomposed by $l$ perfect matching, $M_1, M_2, \cdots, M_l$. Let $A^k_{ij}=[(i, j) \text{ is a matching edge in } M_k]$, then $A^k$ is a permutation matrix. And $M=\sum A^k$.

b. Consider a flow model: $V=\{s, t, u_1, \cdots, u_n, v_1, \cdots, v_n\}$, $E=\{(s, u_i, r_i/2)\} \cup \{(u_i, v_j, 1) \mid M_{ij}=1\} \cup \{(v_i, t, c_i/2)\}$. If the maxflow of this model is $\frac{1}{2}m$ where $m=\sum_{i=1}^n r_i=\sum_{i=1}^n c_i$, then pick a integral max flow, let $M'_{ij}=[(u_i, v_j) \text{ is disappear in the residual graph}]$, such $M'$ fits the need.

Since max flow is equal to min cut, let $(S \subseteq U \cup V, T \subseteq U \cup V)$ be a cut. Let $R=\frac{1}{2}\sum_{i \in U \cap T} r_i$, $C=\frac{1}{2}\sum_{i \in V \cap S} c_i$. Let $W(S, T)$ be $\#\text{edges between } S \text{ and } T$. Then the weight of the cut is

$$
\begin{aligned}
R+C+W(S, T) &= R+C+(m-W(S, S)-W(T, T))
\\
&\ge R+C+m-\min(\sum_{i \in U \cap S} r_i, \sum_{i \in V \cap S} c_i)-\min(\sum_{i \in U \cap T} r_i, \sum_{i \in V \cap T} c_i)
\\
&\ge R+C+m-\min(\sum_{i \in U \cap S} r_i+\sum_{i \in V \cap T} c_i, \sum_{i \in V \cap S} c_i+\sum_{i \in U \cap T} r_i)
\\
&= R+C+m-\min((m-2R)+(m-2C), 2R+2C)
\\
&= \max(3R+3C-m, m-R-C)
\\
&\ge \frac{1}{2}m.
\end{aligned}
$$

So the min cut is no less than $\frac{1}{2}m$, and max flow is no less than $\frac{1}{2}m$. But $\deg s=\frac{1}{2}m$, so max flow is exactly $\frac{1}{2}m$. This completes the proof.
