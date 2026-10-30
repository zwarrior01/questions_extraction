"""Real Numbers worked examples as solutions played by the solution page's own player (QXSolution, inline in the notes).

Each step is (title, items): a string is a written line (inline maths in $...$), a dict is a moving picture
(experiments/solution_player/explain_tools/maths.json): {"tool": "factor_tree", "params": {"n": 96}} or
{"eq": "4L = 38784", "solve": "L"}. Link a picture to the lines before it with "in" (a number written there, else in
the question) and "out" (its answer exactly as written inside $...$ in a line before it): the number flies into the
picture and the answer flies back into its blank place.
"""


def tree(n, out, **params):
    return {"tool": "factor_tree", "params": {"n": n, **params}, "in": str(n), "out": out}


EXAMPLES = {
    "factor-32760": dict(
        problem=r"Factor $32760$ into primes, following successive divisions.",
        ask=r"What is $32760$ as a product of primes?",
        steps=[
            ("Split by the smallest prime each time", [
                r"Divide by 2 while you can, then by 3, then by 5, 7 and 13: every split leaves a prime and a smaller number.",
                r"$32760=2^3\times3^2\times5\times7\times13$",
                tree(32760, r"$2^3\times3^2\times5\times7\times13$", split="smallest")]),
        ],
        model=[r"$32760=2^3\times3^2\times5\times7\times13$"]),
    "factor-123456789": dict(
        problem=r"Verify the stated prime factorisation of $123456789$.",
        ask=r"Is $123456789=3^2\times3607\times3803$, with every factor prime?",
        steps=[
            ("Split it into primes", [
                r"$123456789=3^2\times3607\times3803$",
                tree(123456789, r"$3^2\times3607\times3803$", split="smallest")]),
            ("Check that 3607 and 3803 are prime", [
                r"A composite number has a factor no greater than its square root, so test the primes up to $\sqrt{3607}\approx60$.",
                r"None of $2,3,5,\dots,59$ divides $3607$; none of them, nor $61$, divides $3803$.",
                r"So both are prime, and $123456789=3^2\times3607\times3803$."]),
        ],
        model=[r"$123456789=3^2\times3607\times3803$, and $3607$ and $3803$ are prime."]),
    "example-1": dict(
        problem=r"Example 1: can $4^n$ end in zero for a natural number $n$?",
        ask=r"Can $4^n$ end with the digit $0$?",
        steps=[
            ("What ending in 0 needs", [
                r"A number ending in $0$ is divisible by $10=2\times5$, so $5$ must be one of its primes."]),
            ("The primes of 4ⁿ", [
                r"$4=2^2$, so $4^n=(2^2)^n=2^{2n}$: its only prime is $2$.",
                {"tool": "factor_tree", "params": {"n": 4}, "in": "4", "out": r"$2^2$"}]),
            ("Uniqueness decides", [
                r"By the Fundamental Theorem, $2^{2n}$ has no other prime factorisation, so no $5$ can appear.",
                r"So $4^n$ never ends in $0$."]),
        ],
        model=[r"No: $4^n=2^{2n}$ has no prime factor $5$, so it is never divisible by $10$."]),
    "example-2": dict(
        problem=r"Example 2: find the HCF and LCM of 6 and 20.",
        ask=r"What are $\operatorname{HCF}(6,20)$ and $\operatorname{LCM}(6,20)$?",
        steps=[
            ("Factorise 6", [r"$6=2\times3$", tree(6, r"$2\times3$")]),
            ("Factorise 20", [r"$20=2^2\times5$", tree(20, r"$2^2\times5$")]),
            ("Shared primes give the HCF", [
                r"The only shared prime is 2, at its smaller power: $\operatorname{HCF}(6,20)=2$",
                {"tool": "hcf_lcm", "params": {"a": 6, "b": 20}, "out": r"$2$"}]),
            ("Every prime gives the LCM", [
                r"Every prime at its greatest power: $\operatorname{LCM}(6,20)=2^2\times3\times5=60$."]),
        ],
        model=[r"$6=2\times3$, $20=2^2\times5$", r"$\operatorname{HCF}(6,20)=2$, $\operatorname{LCM}(6,20)=60$"]),
    "example-3": dict(
        problem=r"Example 3: find the HCF of 96 and 404, then find their LCM.",
        ask=r"What are $\operatorname{HCF}(96,404)$ and $\operatorname{LCM}(96,404)$?",
        steps=[
            ("Factorise 96", [r"$96=2^5\times3$", tree(96, r"$2^5\times3$")]),
            ("Factorise 404", [r"$404=2^2\times101$", tree(404, r"$2^2\times101$")]),
            ("Shared primes give the HCF", [
                r"The shared prime is $2$, at the smaller power $2$: $\operatorname{HCF}(96,404)=2^2=4$",
                {"tool": "hcf_lcm", "params": {"a": 96, "b": 404}, "out": r"$2^2=4$"}]),
            ("The LCM from the product", [
                r"$\operatorname{HCF}\times\operatorname{LCM}=96\times404=38784$, so $4\times\operatorname{LCM}=38784$.",
                r"$\operatorname{LCM}(96,404)=9696$",
                {"eq": "4L = 38784", "solve": "L", "in": "38784", "out": r"$9696$"}]),
        ],
        model=[r"$96=2^5\times3$, $404=2^2\times101$", r"$\operatorname{HCF}(96,404)=4$, $\operatorname{LCM}(96,404)=\dfrac{38784}{4}=9696$"]),
    "example-4": dict(
        problem=r"Example 4: find the HCF and LCM of 6, 72 and 120.",
        ask=r"What are the HCF and LCM of $6$, $72$ and $120$?",
        steps=[
            ("Factorise 6", [r"$6=2\times3$", tree(6, r"$2\times3$")]),
            ("Factorise 72", [r"$72=2^3\times3^2$", tree(72, r"$2^3\times3^2$")]),
            ("Factorise 120", [r"$120=2^3\times3\times5$", tree(120, r"$2^3\times3\times5$")]),
            ("Primes in all three give the HCF", [
                r"$2$ and $3$ are in all three, at their smallest powers: $\operatorname{HCF}=2\times3=6$",
                {"tool": "hcf_lcm", "params": {"a": 6, "b": 72, "c": 120}, "out": r"$2\times3=6$"}]),
            ("Every prime gives the LCM", [
                r"Every prime at its greatest power: $\operatorname{LCM}=2^3\times3^2\times5=360$."]),
            ("The product rule is for two numbers", [
                r"$6\times72\times120=51840$, but $\operatorname{HCF}\times\operatorname{LCM}=6\times360=2160$.",
                r"So $\operatorname{HCF}\times\operatorname{LCM}=$ the product holds for two numbers, not automatically for three."]),
        ],
        model=[r"$\operatorname{HCF}(6,72,120)=6$, $\operatorname{LCM}(6,72,120)=360$"]),
    "example-5": dict(
        problem=r"Example 5: prove that $\sqrt3$ is irrational.",
        ask=r"Can $\sqrt3$ be written as $\dfrac{a}{b}$ with whole numbers $a$ and $b$?",
        steps=[
            ("Suppose it is rational", [
                r"Assume $\sqrt3=\dfrac{a}{b}$ with whole numbers $a,b$ sharing no prime, and $b\ne0$."]),
            ("Follow the prime 3", [
                r"Squaring gives $3b^2=a^2$, so $3$ divides $a^2$ and therefore $3$ divides $a$.",
                r"Writing $a=3c$ gives $b^2=3c^2$, so $3$ divides $b$ too.",
                {"tool": "prime_proof", "params": {"show": "sqrt_irrational", "n": 3}, "in": "3"}]),
            ("A contradiction", [
                r"Then $a$ and $b$ share the prime $3$, but they share no prime.",
                r"So the assumption is false: $\sqrt3$ is irrational."]),
        ],
        model=[r"Assuming $\sqrt3=\dfrac{a}{b}$ in lowest terms forces $3$ to divide both $a$ and $b$, a contradiction; so $\sqrt3$ is irrational."]),
    "example-6": dict(
        problem=r"Example 6: show that $5-\sqrt3$ is irrational.",
        ask=r"Can $5-\sqrt3$ be a fraction of whole numbers?",
        steps=[
            ("Suppose it is rational", [r"Assume $5-\sqrt3=\dfrac{a}{b}$ with whole numbers $a,b$ and $b\ne0$."]),
            ("Get √3 alone", [
                r"Write $x$ for $\sqrt3$ and solve: $x=5-\dfrac{a}{b}$",
                {"eq": "5 - x = a/b", "solve": "x", "out": r"$5-\dfrac{a}{b}$"}]),
            ("A contradiction", [
                r"$\sqrt3=5-\dfrac{a}{b}=\dfrac{5b-a}{b}$, and $5b-a$ and $b$ are whole numbers, so $\sqrt3$ would be rational.",
                r"But $\sqrt3$ is irrational, so $5-\sqrt3$ is irrational."]),
        ],
        model=[r"$5-\sqrt3=\dfrac{a}{b}$ would give $\sqrt3=\dfrac{5b-a}{b}$, a rational number; so $5-\sqrt3$ is irrational."]),
    "example-7": dict(
        problem=r"Example 7: show that $3\sqrt2$ is irrational.",
        ask=r"Can $3\sqrt2$ be a fraction of whole numbers?",
        steps=[
            ("Suppose it is rational", [r"Assume $3\sqrt2=\dfrac{a}{b}$ with whole numbers $a,b$ and $b\ne0$."]),
            ("Get √2 alone", [
                r"Write $x$ for $\sqrt2$ and divide the whole fraction by $3$: $x=\dfrac{a}{3b}$",
                {"eq": "3x = a/b", "solve": "x", "out": r"$\dfrac{a}{3b}$"}]),
            ("A contradiction", [
                r"$a$ and $3b$ are whole numbers, so $\sqrt2$ would be rational.",
                r"That contradicts Theorem 1.3, so $3\sqrt2$ is irrational."]),
        ],
        model=[r"$3\sqrt2=\dfrac{a}{b}$ would give $\sqrt2=\dfrac{a}{3b}$, a rational number; so $3\sqrt2$ is irrational."]),
}
