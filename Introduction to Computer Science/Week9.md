# Week9 Homework

By Deng Yufan.

## 1. 3D Reconstruction with Noisy Observations

### a.

We have $X=\frac{u_L}{f}Z=Z/2$, $Y=\frac{v_L}{f}Z=Z/4$, so all possible positions are $(Z/2, Z/4, Z)$ with $Z>0$, and the depth is not unique.

### b.

We have $(\frac{u_L}{f}Z, \frac{v_L}{f}Z, Z)=(\frac{u_R}{f}Z+b, \frac{v_R}{f}Z, Z)$, then we need $v_L=v_R$, $u_L > u_R$, and $Z=\frac{bf}{d}$.

So when $v_L=v_R$, $d > 0$, we have the coor is $(\frac{bu_L}{d}, \frac{bv_L}{d}, \frac{bf}{d})$.

$(u_L, v_L)=(400, 200)$ and $(u_R, v_R)=(200, 220)$ cant from same point, since $v_L \ne v_R$.

### c.

#### i.

$E(a, h, q)=na^2-2(\sum_{i=1}^n u_i) a + f_1(h, q)$, so $\hat a=\overline u$.

$E(a, h, q)=nh^2-2(\sum_{i=1}^n v_i)h+f_2(a, q)$, so $\hat h = \overline v$.

$E(a, h, q)=Sq^2+2(\sum_{i=1}^n c_iu_i)q+f_3(a, h)$, so $\hat q=-\frac{\sum_{i=1}^n c_iu_i}{S}$.

We have $(\hat x, \hat y, \hat z)=(\hat a/\hat q, \hat h/\hat q, f/\hat q)$.

#### ii.

We have $\hat a = \overline u = 400$, $\hat h = \overline v = 200$, $\hat q = 201$. So the point is $(400/201, 200/201, 800/201)$.

### d.

#### i.

We have $E[(\hat q-q)^2]=E[\hat q^2]-2qE[\hat q]+q^2=E[\hat q^2]-q^2$.

And $E[\hat q^2]=\frac{1}{S^2}\sum_{i, j}c_ic_jE[u_iu_j]=\frac{1}{S^2}[S\sigma^2+(\sum_{i=1}^n c_i(a-c_iq))^2]=q^2+\frac{\sigma^2}{S}$.

So $E[(\hat q-q)^2]=\sigma^2/S$.

A: $S=2$, $M_q=\sigma^2/2$. B: $S=8$, $M_q=\sigma^2/8$. C: $S=5/2$, $M_q=2\sigma^2/5$. D: $S=2$, $M_q=\sigma^2/2$.

B has smallest $M_q$. Increase camera not always reduce $M_q$, since add a camera at $c_i=0$ wont change $M_q$.

#### ii.

We have $\hat z = \frac{fb}{d+e}=\frac{fbz}{fbz+ez}$, and $\hat z-z=-\frac{fbe}{d(d+e)}=-\frac{ez^2}{fb+ez}$. $\hat z \in [\frac{fb}{d+\epsilon}, \frac{fb}{d-\epsilon}]=[\frac{fbz}{fb+\epsilon z}, \frac{fbz}{fb-\epsilon z}]=[z-\frac{\epsilon z^2}{fb+\epsilon z}, z+\frac{\epsilon z^2}{fb-\epsilon z}]$. So increase $b$ will lead to inteval shrink.

## 2. Neural Scene Representations and Physics-Grounded Generation

### a.

#### i.

We have $\alpha_i=1-\frac{T_{i+1}}{T_i}=1-\exp(-\int_{t_i}^{t_{i+1}} \sigma_i \text{d}s)=1-\exp(-\sigma_i \Delta_i)$.

$w_i=\int_{t_i}^{t_{i+1}} T(t)\sigma_i \text{d}t=T_i\int_{t_i}^{t_{i+1}} \exp(-\sigma_i(t-t_i))\sigma_i\text{d}t=T_i[-\exp(-\sigma_i(t-t_i))]\mid_{t_i}^{t_{i+1}}=T_i(1-\exp(-\sigma_i\Delta_i))=T_i\alpha_i$.

And $\frac{T_{i+1}}{T_i}=1-\alpha_i$, $T_i=\prod_{j=1}^{i-1} (1-\alpha_j)$.

So $C(r)=\sum_{i=1}^m \int_{t_i}^{t_{i+1}} T(t)\sigma_ic_i\text{d}t=\sum_{i=1}^m w_ic_i$.

#### ii.

$T_1=1$, $T_2=1/2$.

$w_1=1/2$, $w_2=3/8$.

$C(r)=(1/2, 3/8, 0)$.

### b.

#### i.

We have $\mu=E(Y)=AE(X)+b$, $Y-\mu=A(X-E(X))$, then $E[(Y_i-\mu_i)(Y_j-\mu_j)]=E[\langle a_i, X-E(X) \rangle \langle a_j, X-E(X) \rangle]=\sum_{p, q} A_{i, p}A_{j, q}\Sigma_{p, q}=(A\Sigma A^T)_{ij}$.

So covariance of $Y$ is $A\Sigma A^T$.

For the instance, the covariance is $\left[\begin{matrix}5 & 1 \\ 1 & 2\end{matrix}\right]$.

#### ii.

B is correct.

### c.

#### i.

$\Delta^1=(1, 0)$, $\Delta^2=(1, 0)$, $\hat \Delta^1=(1, -0.2)$, $\hat \Delta^2=(1, -0.4)$.

So $L_v=\frac{1}{2}(0.04+0.16)=0.1$.

And $L_f=0.01$.

#### ii.

ABDE.

## Declaration of AI Use

I used AI to translate part of words and help me to understand the statement of the problem.
