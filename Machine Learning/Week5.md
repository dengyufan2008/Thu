# Week5 Homework

By Deng Yufan.

## Prob 1

The thm says for a complex signal, we can with high probability, randomly sample a matrix and sample the signal a few times, then recover the signal. This method is robust with noise.

The main improvement is the thm extend real number to complex number.

## Prob 2

We have $N=\sum_{i=0}^d {n \choose i} \le (n+1)^d$. Let $t_1, t_2, \cdots, t_m$ be $m$ iid in $\{-1, 1\}^n$.

Let $a=[\langle f, \mathcal X_S \rangle]^T$ be $s$-sparse, $A_{iS}=\mathcal X_S(t_i)$, then $Aa=[\sum_S \langle f, \mathcal X_S \rangle \mathcal X_S(t_i)]^T=[f(t_i)]^T$.

Since $\mathcal X_S$ is orthonormal, and $|X_S(x)| \le 1$, we can with probability $1-\delta$ that $\argmin_{Ay=Aa} \lVert y \rVert_1 = \{a\}$, if $\frac{m}{\ln m} \ge CK^2s\ln^2(s)\ln(N)=\tilde O(sd\ln n)$ and $m \ge DK^2s\ln(1/\delta)=O(s)$.

So $m=\tilde O(sd\ln n)$.

## Prob 3

i $\Rightarrow$ ii: For $w \in R^d$, $w \ne 0$, $Xw = 0$, let $w_S = \sum_{i \in S} w^ie_i$, $w_C = \sum_{i \in S^C} w^ie_i$. We have $\argmin_{X\theta=Xw_S} \lVert \theta \rVert_1 = \{w_S\}$, and $X(-w_C)=Xw_S-Xw=Xw_S$, so $\lVert w_C \rVert_1 = \lVert -w_C \rVert_1 > \lVert w_S \rVert_1$.

ii $\Rightarrow$ i: For $\theta^* \in R^d$, $\theta^*_i=0$ for $i \notin S$, for $\hat \theta$ that $\hat \theta \ne \theta^*$, $X \hat \theta=X \theta^*$, let $\theta'=\theta^*-\hat\theta$, we have $\theta' \ne 0$, $X\theta'=0$, so $\lVert \theta'_S \rVert_1 < \lVert \theta'_{S^C} \rVert_1$. Then we have $\lVert \theta^* \rVert_1-\lVert \hat\theta_S \rVert_1 \le \lVert \theta'_S \rVert < \lVert \theta'_{S^C} \rVert_1 = \lVert \hat \theta_{S^C} \rVert_1$, so $\lVert \theta^* \rVert_1 < \lVert \hat \theta \rVert_1$. So $\argmin_{X\theta=X\theta^*} \lVert \theta \rVert_1 = \{\theta^*\}$.

## Prob 4

The claim is false. Consider $\epsilon = \frac{1}{2\lambda}<1$ and $S=\{(-\epsilon, -1), (\epsilon, 1)\}$. For hard-SVM, we have $w=\frac{1}{\epsilon}$, for soft-SVM, we want to minimize $\frac{1}{2}w^2+2\lambda \max(1-\epsilon w, 0)$, so $w=2\lambda\epsilon=1$.

Thus the two result is different.

## Prob 5

Suppose $f$ is bounded, or say $|f(x, y)| \le M$. Otherwise $\max$ and $\min$ is undefined.

For all $B \in [-M, M]$, suppose $\max_y \min_x f(x, y) \ge B$, then $\exist y \forall x, f(x, y) \ge B$. That is $\forall x, \exist y, f(x, y) \ge B$. So $\min_x \max_y f(x, y) \ge B$.

Thus, $\forall B \in [-M, M]$, $\max_y \min_x f(x, y) \ge B \to \min_x \max_y f(x, y) \ge B$, and $\max_y \min_x f(x, y) \in [-M, M]$. So $\min_x \max_y f(x, y) \ge \max_y \min_x f(x, y)$.
