# Week8 Homework

By Deng Yufan.

## 1. Randomized Patrols and Strategic Responses

### a.

$L(p) = \max(1-p_A, 2(1-p_B), 3(1-p_C))$.

For pure strategy $A$, loss = 3; $B$ for 3; $C$ for 2. The best one is strategy $C$, with loss = 2.

$L(1/3, 1/3, 1/3)=2$. So uniform random dont improve.

### b.

When $p_A=0$, we need minimize $\max(2(1-p_B), 3(1-p_C))$ with $p_B+p_C=1$. We must have $2(1-p_B)=3(1-p_C)$, otherwise we can fine tune $p_B$ and $p_C$ to make smaller one larger and larger one smaller, making the loss less.

So $p_B=2/5$, $p_C=3/5$. loss = 6/5.

### c.

We still must have $2(1-p_B)=3(1-p_C)$ and $p_B+p_C=1-p_A$, so $p_B=2/5-(3/5)p_A$, $p_C=3/5-(2/5)p_A$, loss = $6/5(1+p_A)$. So when $p_A=0$ we have minimum loss = $6/5$. The strategy is the same as b.

### d.

$L(p)=3(p_A+p_B)+2p_C$, so $p_A=p_B=0$, $p_C=1$ is optimal with loss = 2.

The conclusion is different, since the set of problem changes, and the attacker can get more information before making decision, making the loss function changes and get larger loss.

## 2. Evaluating AI Systems for Social Good

### Part I

System A: TP=150, FP=20, TN=1780, FN=50. Accur = 96.50%, Prec = 88.23%, Recall = 75.00%, $F_1$ = 81.08%.

System B: TP=180, FP=50, TN=1750, FN=20. Accur = 96.50%, Prec = 78.26%, Recall = 90.00%, $F_1$ = 83.72%.

### Part II

A: $6300+0.05N$, B: $0.35N$. Equal when $N=21000$. When $N$ is larger, $A$ is cheaper.

### Part III

A: $6300+0.05N+0.2N+0.02N=6300+0.27N$.

B: $0.35N+0.08N+0.05N=0.48N$.

Equal when $N=30000$.

## Declaration of AI Use

I used AI to translate part of words.
