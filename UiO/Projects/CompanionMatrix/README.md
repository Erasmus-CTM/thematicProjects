# The companion matrix

* **Languages:** English
* **University:** UiO
* **Authors:** Øyvind Ryan
* **Subject:** Linear Algebra
* **Topic:** Eigenvalues
* **Source:** UiO/LinearAlgebraBook
* **Pages:** [Project](../../LinearAlgebraBook/projects/numeigenvals/companionproject.html)

Project from the book *Linear algebra and numerical methods* (University of Oslo).
It builds on the chapters of the [book](../../LinearAlgebraBook/book/index.html).

> We have learned that we can find the eigenvalues of a matrix by finding the roots of the characteristic polynomial, 
> but finding the roots of a high degree polynomial can be difficult in itself!
> It turns out that this problem can be turned up side down: We can in fact use linear algebra to find the roots of the characteristic polynomial. 
> In fact, most software find eigenvalues by following this approach, rather than finding them directly as roots in a polynomial!
> We shall look at this linear algebra procedure, which can be viewed as a general method for finding roots in polynomials numerically. 
> Given the polynomial 
> $$ p(t)=a_0+a_1t+\cdots + a_{n-1}t^{n-1}+t^n,$$
> we define the companion matrix $C(p)$ by
> $$
> C(p)
> =
> \left(\begin{array}{rrrrr} 
>   0 & 1 & 0 & \cdots & 0 \\ 
>   0 & 0 & 1 & \cdots & 0 \\ 
>   \vdots & \vdots & \vdots & \vdots & \vdots \\ 
>   0 & 0 & 0 & \cdots & 1 \\ 
>   -a_0 & -a_1 & -a_2 & \cdots & -a_{n-1} 
> \end{array}\right).
> $$
