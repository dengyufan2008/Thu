# Week7 Homework

By Deng Yufan without AI.

## Prob 4

Repeat until find no inversion: iterate on the sequence, if $(a_i, a_{i+1})$ is inversion, then swap $a_i$ and $a_{i+1}$ and end this iteration.

So it will take $O(n)$ time to reduce 1 inversion, let $m$=#inversion, then the algorithm is $O(nm)$ < $O(n \log n)$ if $m$ is small.

## Prob 5

Consider a line as a half-plane, which is facing up. We need to calc the intersection of these half-planes.

Sort all lines by the slope, in increasing order. If there are multiple lines with same slope, only retain the upmost one and delete others. Obviously the deleted ones are not visible.

Iterate on these lines. Maintain a stack, initially empty. For a line $z$, while the stack has at least 2 elements, call the most-top line $y$ and second-top line $x$. We calc two point on $x$, $P$ as intersection of $x$ and $y$, $Q$ as intersection of $x$ and $z$. If the x-coordinate of $Q$ is no strictly larger than $P$, we pop $y$ out of the stack and continue to check the new top 2 elements; otherwise we break and add $z$ to the top of the stack.

The answer is exactly all lines in the stack, after iteration.

The sort takes $O(n \log n)$ time, and check and delete takes $O(n)$ by two-pointers, and iteration takes $O(n)$ time, since every element will push and pop at most 1 time. So totally $O(n \log n)$ time.

To prove the correctness, consider all lines in the stack and a new line, which slope is greater than every lines in the stack. Then if the new line $z$ covers one line $x$ in the stack, and line $y$ has greater slope than $x$, $y$ will be covered by $z$ by easy calculation. Moreover, the line has greatest slope will always be visible, if we look at very large $x$-coordinate.

## Prob 6

a. Let $y=F^{-1}(F(x))$, $\omega_N=e^{2\pi i/N}$. We have $\omega_N^N=1$, and

$$
\begin{aligned}
y_m &= \frac{1}{N}\sum_{k=0}^{N-1} \omega_N^{km} \sum_{n=0}^{N-1} \omega_N^{-kn} x_n
\\
&= \frac{1}{N} \sum_{n=0}^{N-1} x_n \sum_{k=0}^{N-1} \omega_N^{-kn} \omega_N^{km}
\\
&= \frac{1}{N} \sum_{n=0}^{N-1} x_n \sum_{k=0}^{N-1} \omega_N^{k(m-n)}
\\
&= \frac{1}{N} \sum_{n=0}^{N-1} x_n [m=n] N
\\
&= x_m.
\end{aligned}
$$

So $F^{-1}(F(x))=x$.

b. We have

$$
\begin{aligned}
(F(x) \cdot F(y))_m &= (\sum_{n=0}^{N-1} \omega_N^{-mn} x_n) (\sum_{n=0}^{N-1} \omega_N^{-mn} y_n)
\\
&= \sum_{n=0}^{N-1} \sum_{i=0}^{N-1} \omega_N^{-mi} \omega_N^{-m(n-i)} x_i y_{n-i \bmod N}
\\
&= \sum_{n=0}^{N-1} \omega_N^{-mn} \sum_{i=0}^{N-1} x_i y_{n-i \bmod N}
\\
&= F(x * y)_m.
\end{aligned}
$$

$$
\begin{aligned}
\frac{1}{N} (F(x) * F(y))_m &= \frac{1}{N} \sum_{i=0}^{N-1} (\sum_{n=0}^{N-1} \omega_N^{-in} x_n) (\sum_{n=0}^{N-1} \omega_N^{-(m-i)n} y_n)
\\
&= \frac{1}{N} \sum_{n=0}^{N-1} \sum_{n'=0}^{N-1} x_ny_{n'} \sum_{i=0}^{N-1} \omega_N^{-in} \omega_N^{-(m-i)n'}
\\
&= \frac{1}{N} \sum_{n=0}^{N-1} \sum_{n'=0}^{N-1} \omega_N^{-mn'} x_ny_{n'} \sum_{i=0}^{N-1} \omega_N^{i(n'-n)}
\\
&= \frac{1}{N} \sum_{n=0}^{N-1} \sum_{n'=0}^{N-1} \omega_N^{-mn'} x_ny_{n'} [n=n'] N
\\
&= \sum_{n=0}^{N-1} \omega_N^{-mn} x_ny_n
\\
&= F(x \cdot y).
\end{aligned}
$$

## Prob 7

Rewrite the formula, we have $L(s, c)=kc^2+-2[\sum_{i=0}^{k-1} (x_i-y_{(i+s) \bmod k})]c+\sum_{i=0}^{k-1} (x_i-y_{(i+s) \bmod k})^2=kc^2+-2[\sum_{i=0}^{k-1} (x_i-y_i)]c+\sum_{i=0}^{k-1} (x_i-y_{(i+s) \bmod k})^2$.

Iterate $c$, we can compute the optimal $s$, as following. Let $f=\sum_{i=0}^{k-1} (x_i-y_i)$, $g_s=\sum_{i=0}^{k-1} (x_i-y_{(i+s) \bmod k})^2$, $g=\min_s g_s$. We have $\min_s \{kc^2+-2fc+g_s\}=kc^2-2fc+g$. If we know $f$ and $g$, this can be computed in $O(1)$ time.

The last problem is to calc $f$ and $g$. $f$ can be computed in $O(n)$ time by definition. And $g_s=\sum_{i=0}^{k-1}(x_i^2+y_i^2)-2\sum_{i=0}^{k-1}x_iy_{(i+s) \bmod k}$. Let $h_s=\sum_{i=0}^{k-1}x_iy_{(i+s) \bmod k}$, $z_i=x_{-i \bmod k}$, then if we can calc $h_s$, $g_s$ can be computed in $O(n)$ time by definition, and $g$ can be computed in $O(n)$ time by definition.

We have $h_s=\sum_{i=0}^{k-1} z_{-i \bmod k} y_{(i+s) \bmod k}$, so $h=z*y=F^{-1}(F(z) \cdot F(y))$. Thus $h$ can calc in $O(n \log n)$ time by FFT.

In total, we need $O(n)$ to calc $f$, $O(n \log n)$ to calc $g$, $O(n)$ to iterate $c$ and calc optimal $s$. So this algorithm is $O(n \log n)$ time.

## Prob 8

a. We prove SUBSETSUM is weakly NPC by give a pseudo-poly algo. Let $W=\sum_{i=1}^n a_i$, then let $f_{i,j}$ represent we consider $a_1, a_2, \cdots, a_i$, and whether possible to find a subset with sum $j$. We have $f_{i, j} = f_{i-1, j} \lor f_{i-1, j-a_i}$ and $f_{0, j}=[j=0]$. The ans is $f_{n, k}$. The correctness is easy to prove by induct on $i$. This algo takes $O(nW)$, which is pseudo-poly. If SUBSETSUM is strongly NPC, then there is no pseudo-poly algo by b. So SUBSETSUM is weakly NPC.

b. We prove strongly NPC deduces no pseudo-poly algo. If there exists pseudo-poly algo, called $A$, and the strongly NPC problem is called $L$. Take $L' \in NP \setminus P$, we have $L' \le_{\text{strongly }P} L$. So decude $x \in L'$ is equivlent to deduce $f(x) \in L$, where $W$ of $f(x)$ is poly, then $A$ can deduce $f(x)$ in poly, so $L'$ is poly. Contradiction.

## Prob 9

Suppose $\sum a_i=nB$.

Consider this instance: For $1 \le i \le 3n$, we have $r_i=1$, $d_i=n(B+1)$, $l_i=a_i$. For $1 \le j < n$, we have $r_{3n+j}=j(B+1)$, $d_{3n+j}=j(B+1)+1$, $l_{3n+j}=1$. Since the max value is $n(B+1)$, and $B \le poly(n)$, then $r_i, d_i, l_i \le poly(n)$.

If this instance has solution, then the $3n+j$-th task must take time from $j(B+1)$ to $j(B+1)+1$, since $d_{3n+j}-r_{3n+j}=l_{3n+j}$. So the other task can only in $[1, B+1], [B+2, 2B+2], \cdots, [(n-1)(B+1)+1, n(B+1)]$. Since $B/4 < a_i < B/2$, every interval has length of $B$, then every inteval contains exactly 3 tasks, and sum of the length of the tasks is no more than $B$. Since $\sum_{i=1}^{3n} l_i=nB$, sum of the length of the tasks in one inteval must be exactly $B$. This is exactly a solution for 3-PARTITION.

If there is a solution of 3-PARTITION, place tasks in the same group to be in a length-B inteval, this forms a solution of the instance.

So 3-PARTITION $\le_{\text{strongly }P}$ This problem.
