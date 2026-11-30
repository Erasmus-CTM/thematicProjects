# Matrices and condition numbers

* **Languages:** English
* **University:** UiO
* **Authors:** Øyvind Ryan
* **Subject:** Linear Algebra
* **Topic:** Condition Numbers
* **Source:** UiO/LinearAlgebraBook
* **Pages:** [Project](../../LinearAlgebraBook/projects/cond/condproject.html)

Project from the book *Linear algebra and numerical methods* (University of Oslo).
It builds on the chapters of the [book](../../LinearAlgebraBook/book/index.html).

> When solving the system  $A\mathbf{x}=\mathbf{b}$ on a computer, the matrix $A$ and the right hand side $\mathbf{b}$ will typically be subject to measurement- or roundoff-errors.
> The computer will therefore really solve a problem on the form. 
> $$(A+E)\mathbf{y}=\mathbf{b}+\mathbf{e},$$
> where $E$/$\mathbf{e}$ is a matrix/vector with smalle elements, and which represent an error from the actual coefficient matrix/right hand side.
> In what follows we will assume for simplicity that there are no errors in the coefficient matrix, so that $E=0$.
