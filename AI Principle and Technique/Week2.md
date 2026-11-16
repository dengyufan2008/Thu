# Week2 Homework

By Deng Yufan.

## Prob 1

### Q1.1

We have

$$
\begin{aligned}
P(C_2 \mid D_2=0) &\propto P(C_2, D_2=0)
\\
&= \sum_{C_1} P(D_2=0 \mid C_2) P(C_2 \mid C_1) P(C_1).
\end{aligned}
$$

So $P(C_2=0,D_2=0)=\frac{1}{2}(1-\epsilon)(1-\eta)+\frac{1}{2}\epsilon(1-\eta)=\frac{1}{2}(1-\eta)$.

$P(C_2=1,D_2=0)=\frac{1}{2}\eta$.

So $P(C_2=1 \mid D_2=0)=\eta$.

### Q1.2

$$
\begin{aligned}
P(C_2 \mid D_2=0, D_3=1) &\propto &P(C_2, D_2=0) P(D_3=1 \mid C_2)
\\
&= &(\sum_{C_1} P(D_2=0 \mid C_2) P(C_2 \mid C_1) P(C_1))
\\
&&(\sum_{C_3} P(D_3=1 \mid C_3) P(C_3 \mid C_2)).
\end{aligned}
$$

So $P(C_2=0, D_2=0, D_3=1)=\frac{1}{2}(1-\eta)[(1-\epsilon)\eta+\epsilon(1-\eta)]$.

$P(C_2=1, D_2=0, D_3=1)=\frac{1}{2}\eta[\epsilon\eta+(1-\epsilon)(1-\eta)]$.

So $P(C_2=1 \mid D_2=0, D_3=1)=\frac{\eta[\epsilon\eta+(1-\epsilon)(1-\eta)]}{(1-\eta)[(1-\epsilon)\eta+\epsilon(1-\eta)]+\eta[\epsilon\eta+(1-\epsilon)(1-\eta)]}$.

### Q1.3

a. $P(C_2=1 \mid D_2=0)=0.2$, $P(C_2=1 \mid D_2=0, D_3=1)=\frac{37}{89}\approx 0.4157$.

b. Since we know that $D_3=1$, we can be more confident about $D_2$ is a wrong sensing but $C_2=C_3$ didnt move and $D_3$ is correct sensing, since wrong sensing is more possible than move.

c. $\epsilon = \frac{1}{2}$. So that $P(C_3 \mid C_2)$ is fixed whatever $C_2$ is, and thus $D_3$ is meaning less.

## Prob 2

### Q2.1

$P(C_{11}=c_{11}, C_{12}=c_{12} \mid E_1=e_1) \propto p(c_{11})p(c_{12})(p_{\mathcal N}(e_{11}; \lVert a_1-c_{11} \rVert, \sigma^2)p_{\mathcal N}(e_{12}; \lVert a_1-c_{12} \rVert, \sigma^2)+p_{\mathcal N}(e_{11}; \lVert a_1-c_{12} \rVert, \sigma^2)p_{\mathcal N}(e_{12}; \lVert a_1-c_{11} \rVert, \sigma^2))$.

### Q2.2

$P(C_{11}=c_{11}, \cdots, C_{1K}=c_{1K} \mid E_1=e_1) \propto \prod_{i=1}^K p(c_{1i}) \sum_{\tau} \prod_{i=1}^K p_{\mathcal N}(e_{1i}; \lVert a_1-c_{1\tau(i)} \rVert, \sigma^2)$.

Since we can do perm. on $c_{1i}$, and this don't change $P$ in the formula before, there is at least $K!$ alignment.

## Prob 3

### Q3.1

Now [10, 14, 14, 18]. Weight [0.2, 0.6, 0.6, 0.6].

$P(X_{t+1}=14 \mid E_{t+1}=e)=0.6$, $P(X_{t+1}=18 \mid E_{t+1}=e)=0.3$.

The claim is not correct, since there are 2 14's and only 1 18 in particle.

### Q3.2

Not correct. Since if there are multiple same positions in particle, we will end up with #moved : #stayed $\approx 4:1$ and this is already considered the probability.

### Q3.3

[0, 0.1): 10, [0.1, 0.7): 14, [0.7, 1): 18.

New particle: [14, 14, 14, 14]. New weights: 1/4 each.

The evidence didnt rule 18 out, just because we havent sampled 18 by chance. This probability is $0.7^4=0.2401$.

### Q3.4

Possible positions: 14, 15.

Cant produce 19, since there is no 18/19 at time $t+1$ and new particle is a "multi subset" of previous particle.

Maybe we can delay the resampling, for example, resample every 5 iteration, for iteration not resampling, we regularize the weights instead. This can maintain low probability events longer, but not forever.

## Prob 4

$\Rarr$: Suppose $X_1, X_2, \cdots, X_n$ is a topological ordering. Let $Pre(X_i)=\{X_1, X_2, \cdots, X_{i-1}\}$, $NonDe'(X_i) = NonDe(X_i) \setminus Pre(X_i)$. We have

$$
\begin{aligned}
p(V)&= \prod_{i=1}^n p(X_i \mid Pre(X_i))
\\
&= \prod_{i=1}^n \sum_{NonDe'(X_i)} p(X_i \mid NonDe'(X_i), Pre(X_i)) p(NonDe'(X_i) \mid Pre(X_i))
\\
&= \prod_{i=1}^n \sum_{NonDe'(X_i)} \frac{p(X_i, NonDe'(X_i), Pre(X_i))}{p(NonDe'(X_i), Pre(X_i))} p(NonDe'(X_i) \mid Pre(X_i))
\\
&= \prod_{i=1}^n \sum_{NonDe'(X_i)} \frac{p(X_i, NonDe(X_i), Pa(X_i))}{p(NonDe(X_i), Pa(X_i))} p(NonDe'(X_i) \mid Pre(X_i))
\\
&= \prod_{i=1}^n \sum_{NonDe'(X_i)} \frac{p(X_i, NonDe(X_i) \mid Pa(X_i))}{p(NonDe(X_i) \mid Pa(X_i))} p(NonDe'(X_i) \mid Pre(X_i))
\\
&= \prod_{i=1}^n \sum_{NonDe'(X_i)} p(X_i \mid Pa(X_i)) p(NonDe'(X_i) \mid Pre(X_i))
\\
&= \prod_{i=1}^n p(X_i \mid Pa(X_i)).
\end{aligned}
$$

$\Larr$: For arbitary $X$, we pick a topological ordering, suppose $X_1, X_2, \cdots, X_n$ and $X_t=X$, such that $NonDe(X_t) = Pre(X_t)$. Let $Suf(X_t)=\{X_{t+1}, X_{t+2}, \cdots, X_n\}$. We have

$$
\begin{aligned}
p(X_t, NonDe(X_t)) &= \sum_{Suf(X_t)} p(V)
\\
&= \sum_{Suf(X_t)} \prod_{i=1}^n p(X_i \mid Pa(X_i))
\\
&= \prod_{i=1}^t p(X_i \mid Pa(X_i)) \sum_{Suf(X_t)} \prod_{i=t+1}^n p(X_i \mid Pa(X_i))
\\
&= \prod_{i=1}^t p(X_i \mid Pa(X_i))
\\
&= p(X_t \mid Pa(X_t)) \prod_{i=1}^{t-1} p(X_i \mid Pa(X_i)).
\end{aligned}
$$

And we have

$$
\begin{aligned}
p(NonDe(X_t)) &= \sum_{X_t} p(X_t, NonDe(X_t))
\\
&= \sum_{X_t} p(X_t \mid Pa(X_t)) \prod_{i=1}^{t-1} p(X_i \mid Pa(X_i))
\\
&= \prod_{i=1}^{t-1} p(X_i \mid Pa(X_i)).
\end{aligned}
$$

So

$$
\begin{aligned}
p(X_t \mid Pa(X_t)) &= \frac{p(X_t, NonDe(X_t))}{p(NonDe(X_t))}
\\
&= \frac{p(X_t, NonDe(X_t), Pa(X_t))}{p(NonDe(X_t), Pa(X_t))}
\\
&= \frac{p(X_t, NonDe(X_t) \mid Pa(X_t))}{p(NonDe(X_t) \mid Pa(X_t))}.
\end{aligned}
$$
