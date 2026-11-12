# Week7 Homework

By Deng Yufan.

## 1.  Bezier Curves and Surfaces

### a.

We have $P_i^1=(1-t)P_i^0+tP_{i+1}^0$, $P_i^2=(1-t)P_i^1+tP_{i+1}^1=(1-t)^2P_i^0+2t(1-t)P_{i+1}^0+t^2P_{i+2}^0$, so $P_0^n=\sum_{i=0}^n{n \choose i}(1-t)^{n-i}t^iP_i^0$.

So $w_i(t)={n \choose i}(1-t)^{n-i}t^i$. This can be easy proven by induct on $n$.

### b.

We have $Q_j(u)=\sum_{i=0}^m {m \choose i}(1-u)^{m-i}u^iP_{ij}$, then $S(u, v)=\sum_{j=0}^n {n \choose j}(1-v)^{n-j}v^j \sum_{i=0}^m {m \choose i}(1-u)^{m-i}u^iP_{ij} = \sum_{i=0}^m\sum_{j=0}^n {m \choose i}(1-u)^{m-i}u^i {n \choose j}(1-v)^{n-j}v^j P_{ij}$.

So $w_{ij}(u,v)={m \choose i}(1-u)^{m-i}u^i {n \choose j}(1-v)^{n-j}v^j$.

### c.

We have $w_{ij}(u, v)=\Big[{m \choose i}(1-u)^{m-i}u^i\Big]\Big[{n \choose j}(1-v)^{n-j}v^j\Big]$.

## 2. Recursive Ray Tracing

### a.

We have $C_1=\frac{3}{4}(0, 1, 0)+\frac{1}{4}(0, 0, 1)=(0, \frac{3}{4}, \frac{1}{4})$.

$C_0=\frac{1}{2}(1, 0, 0)+\frac{1}{2}(0, \frac{3}{4}, \frac{1}{4})=(\frac{1}{2}, \frac{3}{8}, \frac{1}{8})$. Looks like a very dark yellow.

### b.

Let $E_i$ be expected #rays at depth $i$. We have $E_0=1$, $E_{i+1}=E_i(p+2q)$. So $\sum_{i=0}^d E_i = \frac{1-(p+2q)^{d+1}}{1-(p+2q)}$.

## 3. Mass-Spring Simulation

### a.

We have $f=-\frac{\text{d}U}{\text{d}x}=-kx$, so $c=-k$.

### b.

We have $x^{t+1}=x^t+hv^t$, $v^{t+1}=v^t-\frac{hk}{m}x^t$. So

$$
\begin{aligned}
E^{t+1}-E^t &= \frac{1}{2}m(v^{t+1})^2+\frac{1}{2}k(x^{t+1})^2-\frac{1}{2}m(v^t)^2-\frac{1}{2}k(x^t)^2
\\
&= -hkv^tx^t+\frac{h^2k^2}{2m}(x^t)^2+hkv^tx^t+\frac{1}{2}h^2k(v^t)^2
\\
&= \frac{h^2k}{2m}\left[k(x^t)^2+m(v^t)^2\right]
\\
&= \frac{h^2k}{m}E^t.
\end{aligned}
$$

### c.

We have $x^{t+1}=x^t+hv^{t+1}$, $v^{t+1}=v^t-\frac{hk}{m}x^{t+1}$. Then we have $x^{t+1}=\frac{1}{h^2k+m}(mx^t+hmv^t)$, $v^{t+1}=\frac{1}{h^2k+m}(mv^t-hkx^t)$. Let $u=h^2k+m$, we have

$$
\begin{aligned}
E^{t+1}-E^t &= \frac{1}{2}m(v^{t+1})^2+\frac{1}{2}k(x^{t+1})^2-\frac{1}{2}m(v^t)^2-\frac{1}{2}k(x^t)^2
\\
&= \frac{m^3}{2u^2}(v^t)^2+\frac{h^2mk^2}{2u^2}(x^t)^2+\frac{m^2k}{2u^2}(x^t)^2+\frac{h^2m^2k}{2u^2}(v^t)^2-\frac{m}{2}(v^t)^2-\frac{k}{2}(x^t)^2
\\
&= \frac{m^2}{2u}(v^t)^2+\frac{mk}{2u}(x^t)^2-\frac{m}{2}(v^t)^2-\frac{k}{2}(x^t)^2
\\
&= -\frac{h^2mk}{2u}(v^t)^2-\frac{h^2k^2}{2u}(x^t)^2
\\
&= -\frac{h^2k}{u}E^t = -\frac{h^2k}{h^2k+m}E^t.
\end{aligned}
$$

### d.

We have $x^{t+1}-x^t=hv^t+h\theta(v^{t+1}-v^t)$, $v^{t+1}-v^t=-\frac{hk}{m}x^t-\frac{hk}{m}\theta(x^{t+1}-x^t)$. Let $x'=x^{t+1}-x^t$, $v'=v^{t+1}-v^t$, we have $x^t=-\frac{m}{hk}v'-\theta x'$, $v^t=\frac{1}{h}x'-\theta v'$. So

$$
\begin{aligned}
E^{t+1}-E^t &= \frac{1}{2}m(v')^2+mv'v^t+\frac{1}{2}k(x')^2+kx'x^t
\\
&= \frac{1}{2}m(v')^2+mv'(\frac{1}{h}x'-\theta v')+\frac{1}{2}k(x')^2+kx'(-\frac{m}{hk}v'-\theta x')
\\
&= \frac{m(1-2\theta)}{2}(v')^2+\frac{k(1-2\theta)}{2}(x')^2.
\end{aligned}
$$

When $\theta=\frac{1}{2}$, we have $E^t=E^{t+1}$.

## Declaration of AI Use

I used AI to translate part of words.
