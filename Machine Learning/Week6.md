# Week6 Homework

By Deng Yufan.

## Prob 1

Open Interest: Low(6): Up(2), Down(4), Gini(4/9); High(4): Up(2), Down(2), Gini(1/2).

So total Gini is 7/15 $\approx$ 0.467.

Trading Value: Low(3): Down(3), Gini(0); High(7): Up(4), Down(3), Gini(24/49).

So total Gini is 12/35 $\approx$ 0.343.

## Prob 2

a. $E(\bar Z)=\mu$, and $E(Z_b-\mu)(Z_{b'}-\mu)=0$. Then

$$
\begin{aligned}
\text{Var}(\bar Z) &= E(\bar Z-\mu)^2
\\
&= \frac{1}{B^2} E(\sum (Z_b-\mu))^2
\\
&= \frac{1}{B^2} \sum E(Z_b-\mu)^2
\\
&= \frac{\sigma^2}{B}.
\end{aligned}
$$

b. $\text{Cov}(T_b(x), T_{b'}(x))=\text{Corr}(T_b(x), T_{b'}(x)) \sqrt{\text{Var}(T_b(x))\text{Var}(T_{b'}(x))}=\rho \sigma^2$.

$$
\begin{aligned}
\text{Var}(\hat f_{RF}(x)) &= \frac{1}{B^2} \text{Var}(\sum T_b(x))
\\
&= \frac{1}{B^2} \left[\sum \text{Var}(T_b(x)) + \sum \text{Cov}(T_b(x), T_{b'}(x))\right]
\\
&= \frac{1}{B^2} (B\sigma^2+2{B \choose 2}\rho \sigma^2)
\\
&= (\frac{1}{B}+\frac{B-1}{B} \rho)\sigma^2
\\
&= \sigma^2(\frac{1-\rho}{B}+\rho).
\end{aligned}
$$

c. Random feature selection makes those trees that dominate feature is not selected to perform more different to the others, making the correlation smaller. Then by formula in b., we can get a smaller variance.

## Prob 3

Consider this MWU set: $D \in \Delta_n = \{x \in [0, 1]^n \mid \lVert x \rVert_1=1\}$, $\ell_t^i=y^ih_t(x^i)$.

Then the update rule for $D$ is $D_{t+1}^i=R(D_t^ie^{-\eta\ell_t^i})=R(D_t^ie^{-a_ty^ih_t(x^i)})$, when $\eta=a_t$, $R(x) = \frac{x}{\lVert x \rVert_1}$.

Since MWU is a special case of MD (proved in Week 2 Prob 4 c.), adaboost is also a special case of MD.

## Prob 4

a. $-\frac{\partial L}{\partial F}=1 \text{ if } y > F \text{ else } -1 \text{ if } y < F \text{ else undefined}$.

b. Since $\sigma'(F)=\sigma(F)(1-\sigma(F))$, $-\frac{\partial L}{\partial F}=y\sigma(F)$.

c.

i. $-\frac{\partial L}{\partial F}=ye^{-yF}$.

ii. weight factor = abs(negative gradient). This make the distribution more concerned about samples that has big loss.
