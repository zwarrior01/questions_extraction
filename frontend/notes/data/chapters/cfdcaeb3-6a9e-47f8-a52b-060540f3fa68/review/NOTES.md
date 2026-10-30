# Class 10 Mathematics — Real Numbers

This text edition accompanies the JSON notes and live maths figures. See [the review report](REPORT.md) for validation and source notes.


## 1.1 Introduction

[Phone screenshot](screenshots/1.1.png)

**Real numbers** are revisited through two connected ideas: factoring integers into primes and proving that certain numbers are irrational. Prime factorisation describes how composite integers are built. Its uniqueness then supports divisibility arguments used in irrationality proofs.

**Prime factorisation** — Prime factorisation expresses a composite integer as a product of primes, uniquely except for the order of those factors.

**Euclidean division** — Dividing a positive integer $a$ by a positive integer $b$ gives a quotient and a remainder $r$ with $0\le r<b$.

$$a=bq+r,\qquad 0\le r<b$$

The quotient counts complete groups of the divisor, and the remainder is what is left. A remainder equal to or larger than the divisor would allow another complete group, so it would not be the final remainder. Euclid’s algorithm is mentioned here as an application of this division idea.

**Connections in the chapter**

- Use prime factors to represent composite integers and find HCF and LCM.
- Use prime divisibility of squares to prove the irrationality of $\sqrt2$ and $\sqrt3$.
- Recognise $\sqrt5$ as another irrationality application mentioned in the preview.
- Recognise the previewed connection between denominator factors and rational decimal expansions.

The developed sections below concern the Fundamental Theorem of Arithmetic and irrational numbers. The Euclid-algorithm and decimal-expansion ideas are introductory connections here; no separate algorithm or denominator-classification procedure is needed for the arguments that follow.

**Check yourself**

For positive divisor $b$, what condition must a final remainder satisfy?

- A. $0\le r<b$
- B. $r>b$
- C. $r=b$
- D. $r<0$

Answer: **A**. The remainder is nonnegative and too small to contain another complete group of the divisor.

What does uniqueness of prime factorisation allow?

- A. Different prime collections for the same integer
- B. Only one possible factor-tree shape
- C. A composite integer without any prime factor
- D. The same prime factors in a different order

Answer: **D**. The factor order may change, but the prime factors and their multiplicities do not.

**Explain:** Explain how the chapter’s two principal ideas are connected.

- Prime factorisation expresses composite integers as products of primes.
- The factors are unique except for their order.
- This uniqueness yields divisibility information about squares.
- Divisibility is then used to obtain contradictions in irrationality proofs.

### Quick recap

- Prime factorisation expresses a composite integer as a product of primes.
- The prime factors are unique apart from their order.
- Division by a positive integer leaves a remainder satisfying $0\le r<b$.
- Prime-factor arguments support proofs about irrational numbers.
- Euclid’s algorithm and rational decimals are previewed connections here.

## 1.2 The Fundamental Theorem of Arithmetic

[Phone screenshot](screenshots/1.2.png)

Multiplying primes produces integers, and a prime may be used repeatedly. There are infinitely many primes. The central question is whether every composite integer can be built from primes, and whether its prime factors are determined uniquely.

**Building integers, with repeated prime factors allowed**

| Prime product | Integer |
| --- | --- |
| $7\times11\times23$ | 1771 |
| $3\times7\times11\times23$ | 5313 |
| $2\times3\times7\times11\times23$ | 10626 |
| $2^3\times3\times7^3$ | 8232 |
| $2^2\times3\times7\times11\times23$ | 21252 |

A **factor tree** starts from an integer and splits it into factors, continuing until the factors are prime. For $32760$, the repeated prime factors gather into $2^3\times3^2\times5\times7\times13$. Different splits can produce the same collection of primes; a tree is a method of finding factors, not a new factorisation rule.

**Worked example**

Factor $32760$ into primes, following successive divisions.

1. $32760=2\times16380$.
2. $16380=2\times8190$ and $8190=2\times4095$.
3. $4095=3\times1365$ and $1365=3\times455$.
4. $455=5\times91$ and $91=7\times13$.
5. The prime leaves are $2,2,2,3,3,5,7,13$, giving $32760=2^3\times3^2\times5\times7\times13$.

**rn-32760-tree**

Play: follow the successive smallest-prime splits of 32760. Watch the prime leaves stop splitting and gather into powers; tap “split another way” to compare a different tree with the same primes.

**Theorem 1.1: Fundamental Theorem of Arithmetic** — Every composite number can be expressed as a product of primes, and this factorisation is unique, apart from the order in which the prime factors occur.

The products $2\times3\times5\times7$ and $3\times5\times7\times2$ are the same prime factorisation, because they contain the same primes with the same multiplicities. Sorting primes in nondecreasing order removes the remaining freedom of ordering. Repeated occurrences of a prime can then be combined as a power.

**An ordered prime representation**

$$x=p_1\times p_2\times\dots\times p_n,\qquad p_1\le p_2\le\dots\le p_n$$

**Worked example**

Verify the stated prime factorisation of $123456789$.

1. $3607\times3803=13717421$ and $3^2\times13717421=123456789$.
2. To check that $3607$ and $3803$ are prime, test prime divisors no greater than their square roots. If a composite is a product of two factors, at least one factor is no greater than its square root.
3. For $3607$, the prime candidates are $2,3,5,7,11,13,17,19,23$ and $29,31,37,41,43,47,53,59$; none divides it.
4. For $3803$, test the same candidates and also $61$; none divides it.
5. Therefore $123456789=3^2\times3607\times3803$, with the primes in nondecreasing order.

**rn-123456789-tree**

Play: watch 123456789 split until the two copies of 3 and the primes 3607 and 3803 remain. At the end, the repeated copies of 3 gather into a power.

An equivalent result occurs in **Euclid’s Elements, Book IX, Proposition 14**. The first correct proof is credited to **Carl Friedrich Gauss (1777–1855)** in **Disquisitiones Arithmeticae**. Gauss is historically known by the epithet “Prince of Mathematicians”.

**Worked example**

Example 1: can $4^n$ end in zero for a natural number $n$?

1. A number ending in zero is divisible by five.
2. But $4^n=(2^2)^n=2^{2n}$ has only the prime factor 2.
3. Uniqueness of prime factorisation prevents a factor 5 from appearing in that number. Therefore it cannot end in zero.

**HCF from prime factors** — The HCF is obtained by taking the smallest power of each prime common to all the given numbers and multiplying these powers.

**LCM from prime factors** — The LCM is obtained by taking the greatest power of every prime occurring in the given numbers and multiplying these powers.

**Worked example**

Example 2: find the HCF and LCM of 6 and 20.

1. $6=2\times3$ and $20=2^2\times5$.
2. The only common prime is 2, with smaller exponent 1, so $\operatorname{HCF}(6,20)=2$.
3. The greatest required powers are $2^2,3,5$, so $\operatorname{LCM}(6,20)=2^2\times3\times5=60$.

**rn-6-20**

Play: matching factors 2 meet in the overlap. Watch the overlap produce the HCF and all factors together produce the LCM.

**HCF–LCM identity for two positive integers**

$$\operatorname{HCF}(a,b)\times\operatorname{LCM}(a,b)=a\times b$$

For 6 and 20, the identity gives $2\times60=6\times20=120$. Once the HCF of two positive integers is known, divide their product by that HCF to obtain the LCM.

**Worked example**

Example 3: find the HCF of 96 and 404, then find their LCM.

1. $96=2^5\times3$ and $404=2^2\times101$.
2. The shared prime is 2 and the smaller exponent is 2, so $\operatorname{HCF}(96,404)=2^2=4$.
3. $96\times404=38784$.
4. $\operatorname{LCM}(96,404)=38784/4=9696$.

**rn-96-404**

Play: two copies of the shared prime 2 meet in the overlap. Watch the unmatched factors remain on their own sides.

**Worked example**

Example 4: find the HCF and LCM of 6, 72 and 120.

1. $6=2\times3$, $72=2^3\times3^2$, and $120=2^3\times3\times5$.
2. The common primes with their smallest exponents give $\operatorname{HCF}(6,72,120)=2\times3=6$.
3. The greatest powers of all occurring primes give $\operatorname{LCM}(6,72,120)=2^3\times3^2\times5=360$.
4. Here $6\times72\times120=51840$, whereas $6\times360=2160$. The two-number product identity cannot be applied automatically to three numbers.

**rn-6-72-120**

Play: watch each prime move into the region shared by exactly the numbers that contain it. The factors in all three circles give HCF 6; all regions together give LCM 360.

**Choose the primes and their powers separately**

| Decision | HCF | LCM |
| --- | --- | --- |
| Which primes? | Only those common to every number | Every prime appearing in any number |
| Which exponent? | Smallest among the given numbers | Greatest among the given numbers |
| Example: 6 and 20 | 2 | 60 |
| Example: 6, 72 and 120 | 6 | 360 |

**Trap:** Using $\operatorname{HCF}\times\operatorname{LCM}$ as the product of three numbers is not a general rule. Example 4 gives different products. This does not mean equality is impossible for every triple; it means the two-number identity is not universal for triples.

**Check yourself**

For HCF, which exponents of the common prime factors are used?

- A. The smallest exponents
- B. The greatest exponents
- C. The sum of all exponents
- D. Only exponents equal to 2

Answer: **A**. The HCF must divide every number, so each common prime is limited by its smallest available exponent.

Why can $4^n$ not end in zero?

- A. Every power ends in 4
- B. It is odd
- C. It contains a prime factor 5
- D. Its prime factorisation contains only 2

Answer: **D**. A final zero requires a factor 5, which cannot occur in the prime factorisation of $2^{2n}$.

**Explain:** Explain how unique prime factorisation is used in finding HCF and LCM.

- Write every given integer as a product of prime powers.
- The HCF uses common primes with their smallest exponents.
- The LCM uses all occurring primes with their greatest exponents.
- For two positive integers, the HCF–LCM product equals the product of the numbers; do not assume this universally for triples.

### Quick recap

- Every composite integer is a product of primes, uniquely apart from order.
- Ordered prime factors can be collected into a unique prime-power representation.
- $32760=2^3\times3^2\times5\times7\times13$.
- $4^n=2^{2n}$ has no prime factor 5 and cannot end in zero.
- HCF uses common primes with their smallest exponents.
- LCM uses every occurring prime with its greatest exponent.
- For two positive integers, HCF × LCM equals their product.
- For three numbers, compute from prime powers rather than assuming the same product identity.

## 1.3 Revisiting Irrational Numbers

[Phone screenshot](screenshots/1.3.png)

**Irrational number** — An irrational number cannot be expressed as $p/q$, where $p$ and $q$ are integers and $q\ne0$.

Rational and irrational numbers together form the real numbers. The irrational examples considered include $\sqrt2$, $\sqrt3$, $\sqrt{15}$, $\pi$ and $\sqrt2/\sqrt3$. The nonrepeating decimal $0.10110111011110\ldots$ is another listed example.

**Theorem 1.2: prime divisibility of a square** — Let $p$ be prime and $a$ a positive integer. If $p$ divides $a^2$, then $p$ divides $a$.

$$p\mid a^2\ \Longrightarrow\ p\mid a\qquad(p\text{ prime})$$

**Why Theorem 1.2 follows from unique prime factorisation**

If $a=1$, the premise cannot hold. For $a>1$, write its prime factors, allowing repetitions.

$$a=p_1\times p_2\times\dots\times p_n$$

Every integer greater than one is prime or has a prime factorisation.

$$a^2=p_1^2\times p_2^2\times\dots\times p_n^2$$

Squaring doubles each prime multiplicity but introduces no new prime.

$$p\mid a^2\ \Longrightarrow\ p=p_i\text{ for some }i$$

Uniqueness means that any prime divisor must occur among those prime factors.

$$p\mid a$$

That same prime occurs in the factorisation of the original integer.

Result: $p\mid a^2\ \Longrightarrow\ p\mid a$

Using the earlier factorisation $6=2\times3$, take $a=6$ and $p=2$. Squaring repeats the prime factors: $6^2=(2\times3)\times(2\times3)$. The prime 2 dividing the square was already a factor of 6. The written argument above proves this for any prime $p$, not just this illustration.

**rn-prime-square**

Play: watch the prime chips of 6 make two copies for its square. Follow the highlighted prime 2 back to the original chips; squaring has introduced no new prime.

A **proof by contradiction** starts by assuming the opposite of the desired statement and derives an impossibility. To test the rationality of a positive square root, start with a ratio of integers and reduce it to $a/b$ in **lowest terms**. The positive integers $a,b$ then have no common factor greater than 1.

**Theorem 1.3** — The number $\sqrt2$ is irrational.

**Proof of Theorem 1.3**

Assume $\sqrt2$ is rational: begin with $r/s$ and reduce to $a/b$ with $a,b$ coprime and $b\ne0$.

$$\sqrt2=\frac ab\quad\Longrightarrow\quad b\sqrt2=a$$

Multiply by the nonzero denominator.

$$2b^2=a^2$$

Square both sides, so 2 divides the square of the numerator.

$$2\mid a^2\quad\Longrightarrow\quad2\mid a,\qquad a=2c$$

Apply Theorem 1.2 to the prime 2.

$$2b^2=(2c)^2=4c^2\quad\Longrightarrow\quad b^2=2c^2$$

Substitute and divide both sides by 2.

$$2\mid b^2\quad\Longrightarrow\quad2\mid b$$

Apply Theorem 1.2 again.

$$2\mid a\text{ and }2\mid b$$

This contradicts the assumption that numerator and denominator are coprime.

Result: $\sqrt2\notin\mathbb Q$

**rn-sqrt2-proof**

Play: begin with coprime numerator and denominator bags. Watch the prime 2 be forced into both bags until the “nothing in common” condition breaks; compare each stage with the written $\sqrt2$ proof.

**Worked example**

Example 5: prove that $\sqrt3$ is irrational.

1. Assume $\sqrt3=a/b$ with positive coprime integers $a,b$ and $b\ne0$.
2. $b\sqrt3=a$, so $3b^2=a^2$. Thus $3\mid a^2$, and Theorem 1.2 gives $3\mid a$.
3. Write $a=3c$. Then $3b^2=(3c)^2=9c^2$, giving $b^2=3c^2$.
4. Now $3\mid b^2$ gives $3\mid b$. Both $a$ and $b$ have factor 3, contradicting lowest terms.
5. The rationality assumption is false, so $\sqrt3$ is irrational.

**rn-sqrt3-proof**

Play: follow the prime 3 into the numerator bag and then the denominator bag. Watch the common factor contradict lowest terms, as in the written $\sqrt3$ proof.

**Combining a rational number with an irrational number**

- Adding or subtracting an irrational and a rational number gives an irrational number.
- Multiplying an irrational number by a **nonzero** rational number gives an irrational number.
- Dividing an irrational number by a **nonzero** rational number gives an irrational number.

The nonzero condition matters for multiplication: multiplying any number by zero gives the rational number zero. Division by zero is undefined. The following examples use contradiction to turn a proposed rational expression back into a square root already proved irrational.

**Worked example**

Example 6: show that $5-\sqrt3$ is irrational.

1. Assume $5-\sqrt3=a/b$, where $a,b$ are integers and $b\ne0$.
2. Rearrange: $\sqrt3=5-a/b=(5b-a)/b$.
3. The numerator $5b-a$ is an integer and the denominator $b$ is a nonzero integer, so the right side is rational.
4. This contradicts the irrationality of $\sqrt3$. Hence $5-\sqrt3$ is irrational.

For the algebraic rearrangement only, let $x=\sqrt3$. The assumed equation is then $5-x=a/b$. Isolating $x$ shows why the assumption would make the known irrational number equal to a rational expression.

**rn-shifted-root**

Play: follow the rearrangement of $5-x=a/b$ until $x$ is isolated. Here $x=\sqrt3$; the written proof explains why the resulting rational expression is a contradiction.

**Worked example**

Example 7: show that $3\sqrt2$ is irrational.

1. Assume $3\sqrt2=a/b$, with integers $a,b$ and $b\ne0$.
2. Dividing by 3 gives $\sqrt2=a/(3b)$.
3. The numerator $a$ is an integer and the denominator $3b$ is a nonzero integer, so this would make $\sqrt2$ rational.
4. That contradicts Theorem 1.3. Therefore $3\sqrt2$ is irrational.

For the rearrangement, write $x=\sqrt2$, so the rationality assumption becomes $3x=a/b$. Dividing by 3 acts on the entire quotient. It gives $x=a/(3b)$, not an expression that multiplies the numerator by 3.

**rn-scaled-root**

Play: watch the factor 3 divide the whole right-hand quotient as $x$ is isolated. Here $x=\sqrt2$; compare the final denominator with the written proof.

**Reader-note identity: three-number LCM**

$$\operatorname{LCM}(p,q,r)=\frac{p\times q\times r\times\operatorname{HCF}(p,q,r)}{\operatorname{HCF}(p,q)\times\operatorname{HCF}(q,r)\times\operatorname{HCF}(p,r)}$$

Here $p,q,r$ are positive integers. This formula belongs to the three-number HCF–LCM reader note.

**Reader-note identity: three-number HCF**

$$\operatorname{HCF}(p,q,r)=\frac{p\times q\times r\times\operatorname{LCM}(p,q,r)}{\operatorname{LCM}(p,q)\times\operatorname{LCM}(q,r)\times\operatorname{LCM}(p,r)}$$

These identities replace an unjustified extension of the two-number product rule. They do not say the simpler equality is impossible for every triple.

**Trap:** Finding that both numerator and denominator share a factor is a contradiction only after they were chosen in lowest terms. State coprimality before the square-root proof, then identify the common prime that violates it.

**Check yourself**

Why does $2\mid a^2$ imply $2\mid a$ in the square-root proof?

- A. 2 is prime and Theorem 1.2 applies
- B. Every integer is prime
- C. Every divisor is an even number
- D. Squaring removes all odd factors

Answer: **A**. A prime dividing a square must occur among the prime factors of the original integer.

What contradiction results from assuming $3\sqrt2=a/b$?

- A. It would show that $\sqrt2$ is an integer directly
- B. It would make $b=0$ necessarily
- C. It would make 3 irrational
- D. It would make $\sqrt2=a/(3b)$ rational

Answer: **D**. The assumed ratio gives a ratio-of-integers representation of the already-proved irrational number $\sqrt2$.

**Explain:** Explain the contradiction strategy for the square-root and shifted/scaled examples.

- For a square root, assume a rational representation and reduce it to coprime numerator and denominator.
- Use prime divisibility of squares to force the same prime to divide both, contradicting coprimality.
- For shifted or scaled expressions, assume rationality and isolate a square root already proved irrational.
- The resulting ratio of integers contradicts that known irrationality.

### Quick recap

- Rationals and irrationals together form the real numbers.
- An irrational number has no representation $p/q$ with integers $p,q$ and $q\ne0$.
- If prime $p$ divides $a^2$, then $p$ divides $a$.
- The proofs for $\sqrt2$ and $\sqrt3$ contradict a lowest-terms rational representation.
- A rational shift of an irrational remains irrational.
- A nonzero rational multiple or divisor preserves irrationality.
- $5-\sqrt3$ and $3\sqrt2$ are irrational by isolating known irrational square roots.
- The reader-note three-number identities include pairwise HCFs or pairwise LCMs.
