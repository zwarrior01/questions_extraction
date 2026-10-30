from author import *

BLOCKS=[
 D('irrational-definition','Irrational number',r'An irrational number cannot be expressed as $\dfrac{p}{q}$, where $p$ and $q$ are integers and $q\ne0$.',quick='An irrational number has no ratio-of-integers representation with nonzero denominator.'),
 P('real-number-classes',r'Rational and irrational numbers together form the real numbers. The irrational examples considered include $\sqrt2$, $\sqrt3$, $\sqrt{15}$, $\pi$ and $\dfrac{\sqrt2}{\sqrt3}$. The nonrepeating decimal $0.10110111011110\ldots$ is another listed example.'),
 D('prime-square-theorem','Theorem 1.2: prime divisibility of a square','Let $p$ be prime and $a$ a positive integer. If $p$ divides $a^2$, then $p$ divides $a$.',latex=r'p \text{ divides } a^2\ \Longrightarrow\ p \text{ divides } a',quick='A prime dividing a square also divides the integer being squared.'),
 DER('prime-square-proof','Why Theorem 1.2 follows from unique prime factorisation','If $a=1$, the premise cannot hold. For $a>1$, write its prime factors, allowing repetitions.',[
 (r'a=p_1\times p_2\times\dots\times p_n','Every integer greater than one is prime or has a prime factorisation.'),
 (r'a^2=p_1^2\times p_2^2\times\dots\times p_n^2','Squaring doubles each prime multiplicity but introduces no new prime.'),
 (r'p \text{ divides } a^2\ \Longrightarrow\ p=p_i\text{ for some }i','Uniqueness means that any prime divisor must occur among those prime factors.'),
 (r'p \text{ divides } a','That same prime occurs in the factorisation of the original integer.')],
 r'p \text{ divides } a^2\ \Longrightarrow\ p \text{ divides } a','Squaring repeats prime factors; it does not introduce a new prime.',level='more'),
 P('prime-square-animation',r'Using the earlier factorisation $6=2\times3$, take $a=6$ and $p=2$. Squaring repeats the prime factors: $6^2=(2\times3)\times(2\times3)$. The prime 2 dividing the square was already a factor of 6. The written argument above proves this for any prime $p$, not just this illustration.'),
 maths_figure('rn-prime-square','prime_proof',{'show':'square_divides','a':6,'p':2,'at':0},'Play: watch the prime chips of 6 make two copies for its square. Follow the highlighted prime 2 back to the original chips; squaring has introduced no new prime.'),
 P('contradiction-method',r'A **proof by contradiction** starts by assuming the opposite of the desired statement and derives an impossibility. To test the rationality of a positive square root, start with a ratio of integers and reduce it to $\dfrac{a}{b}$ in **lowest terms**. The positive integers $a,b$ then have no common factor greater than 1.'),
 D('sqrt-two-theorem','Theorem 1.3',r'The number $\sqrt2$ is irrational.',quick='The square root of 2 is irrational.'),
 DER('sqrt-two-proof','Proof of Theorem 1.3',r'Assume $\sqrt2$ is rational: begin with $\dfrac{r}{s}$ and reduce to $\dfrac{a}{b}$ with $a,b$ coprime and $b\ne0$.',[
 (r'\sqrt2=\frac ab\quad\Longrightarrow\quad b\sqrt2=a','Multiply by the nonzero denominator.'),
 (r'2b^2=a^2','Square both sides, so 2 divides the square of the numerator.'),
 (r'2 \text{ divides } a^2\quad\Longrightarrow\quad2 \text{ divides } a,\qquad a=2c','Apply Theorem 1.2 to the prime 2.'),
 (r'2b^2=(2c)^2=4c^2\quad\Longrightarrow\quad b^2=2c^2','Substitute and divide both sides by 2.'),
 (r'2 \text{ divides } b^2\quad\Longrightarrow\quad2 \text{ divides } b','Apply Theorem 1.2 again.'),
 (r'2 \text{ divides } a\text{ and }2 \text{ divides } b','This contradicts the assumption that numerator and denominator are coprime.')],
 r'\sqrt2\notin\mathbb Q',r'Assuming a lowest-terms rational form for $\sqrt2$ forces both numerator and denominator to be even.'),
 maths_figure('rn-sqrt2-proof','prime_proof',{'show':'sqrt_irrational','n':2,'at':0},r'Play: begin with coprime numerator and denominator bags. Watch the prime 2 be forced into both bags until the “nothing in common” condition breaks; compare each stage with the written $\sqrt2$ proof.'),
 EX('example-5',r'Example 5: prove that $\sqrt3$ is irrational.',[
 r'Assume $\sqrt3=\dfrac{a}{b}$ with positive coprime integers $a,b$ and $b\ne0$.',
 r'$b\sqrt3=a$, so $3b^2=a^2$. Thus $3$ divides $a^2$, and Theorem 1.2 gives $3$ divides $a$.',
 r'Write $a=3c$. Then $3b^2=(3c)^2=9c^2$, giving $b^2=3c^2$.',
 r'Now $3$ divides $b^2$, so Theorem 1.2 gives $3$ divides $b$. Both $a$ and $b$ have factor 3, contradicting lowest terms.',
 r'The rationality assumption is false, so $\sqrt3$ is irrational.']),
 maths_figure('rn-sqrt3-proof','prime_proof',{'show':'sqrt_irrational','n':3,'at':0},r'Play: follow the prime 3 into the numerator bag and then the denominator bag. Watch the common factor contradict lowest terms, as in the written $\sqrt3$ proof.'),
 L('rational-irrational-rules',[
 'Adding or subtracting an irrational and a rational number gives an irrational number.',
 'Multiplying an irrational number by a **nonzero** rational number gives an irrational number.',
 'Dividing an irrational number by a **nonzero** rational number gives an irrational number.'],title='Combining a rational number with an irrational number'),
 P('why-nonzero','The nonzero condition matters for multiplication: multiplying any number by zero gives the rational number zero. Division by zero is undefined. The following examples use contradiction to turn a proposed rational expression back into a square root already proved irrational.'),
 EX('example-6',r'Example 6: show that $5-\sqrt3$ is irrational.',[
 r'Assume $5-\sqrt3=\dfrac{a}{b}$, where $a,b$ are integers and $b\ne0$.',
 r'Rearrange: $\sqrt3=5-\dfrac{a}{b}=\dfrac{5b-a}{b}$.',
 r'The numerator $5b-a$ is an integer and the denominator $b$ is a nonzero integer, so the right side is rational.',
 r'This contradicts the irrationality of $\sqrt3$. Hence $5-\sqrt3$ is irrational.']),
 P('shift-figure-context',r'For the algebraic rearrangement only, let $x=\sqrt3$. The assumed equation is then $5-x=\dfrac{a}{b}$. Isolating $x$ shows why the assumption would make the known irrational number equal to a rational expression.'),
 maths_figure('rn-shifted-root','equation_steps',{'equation':'5 - x = a/b','solve':'x','at':0},r'Play: follow the rearrangement of $5-x=\dfrac{a}{b}$ until $x$ is isolated. Here $x=\sqrt3$; the written proof explains why the resulting rational expression is a contradiction.'),
 EX('example-7',r'Example 7: show that $3\sqrt2$ is irrational.',[
 r'Assume $3\sqrt2=\dfrac{a}{b}$, with integers $a,b$ and $b\ne0$.',
 r'Dividing by 3 gives $\sqrt2=\dfrac{a}{3b}$.',
 r'The numerator $a$ is an integer and the denominator $3b$ is a nonzero integer, so this would make $\sqrt2$ rational.',
 r'That contradicts Theorem 1.3. Therefore $3\sqrt2$ is irrational.']),
 P('scale-figure-context',r'For the rearrangement, write $x=\sqrt2$, so the rationality assumption becomes $3x=\dfrac{a}{b}$. Dividing by 3 acts on the entire quotient. It gives $x=\dfrac{a}{3b}$, not an expression that multiplies the numerator by 3.'),
 maths_figure('rn-scaled-root','equation_steps',{'equation':'3x = a/b','solve':'x','at':0},r'Play: watch the factor 3 divide the whole right-hand quotient as $x$ is isolated. Here $x=\sqrt2$; compare the final denominator with the written proof.'),
 FX('triple-lcm-identity','Reader-note identity: three-number LCM',r'\operatorname{LCM}(p,q,r)=\frac{p\times q\times r\times\operatorname{HCF}(p,q,r)}{\operatorname{HCF}(p,q)\times\operatorname{HCF}(q,r)\times\operatorname{HCF}(p,r)}','The three-number LCM identity uses all three pairwise HCFs.',note='Here $p,q,r$ are positive integers. This formula belongs to the three-number HCF–LCM reader note.'),
 FX('triple-hcf-identity','Reader-note identity: three-number HCF',r'\operatorname{HCF}(p,q,r)=\frac{p\times q\times r\times\operatorname{LCM}(p,q,r)}{\operatorname{LCM}(p,q)\times\operatorname{LCM}(q,r)\times\operatorname{LCM}(p,r)}','The three-number HCF identity uses all three pairwise LCMs.',note='These identities replace an unjustified extension of the two-number product rule. They do not say the simpler equality is impossible for every triple.'),
 TRAP('lowest-terms-trap','Finding that both numerator and denominator share a factor is a contradiction only after they were chosen in lowest terms. State coprimality before the square-root proof, then identify the common prime that violates it.',quick='Choose a coprime numerator and denominator before deriving their common prime factor.'),
 CHK('check-irrationality',[
 (r'In the square-root proof, why does 2 dividing $a^2$ mean that 2 divides $a$?',['Every divisor is an even number','Every integer is prime','2 is prime and Theorem 1.2 applies','Squaring removes all odd factors'],2,'A prime dividing a square must occur among the prime factors of the original integer.'),
 (r'What contradiction results from assuming $3\sqrt2=\dfrac{a}{b}$?',[r'It would make $\sqrt2=\dfrac{a}{3b}$ rational','It would make $b=0$ necessarily','It would make 3 irrational',r'It would show that $\sqrt2$ is an integer directly'],0,r'The assumed ratio gives a ratio-of-integers representation of the already-proved irrational number $\sqrt2$.')],
 ('Explain the contradiction strategy for the square-root and shifted/scaled examples.', ['For a square root, assume a rational representation and reduce it to coprime numerator and denominator.','Use prime divisibility of squares to force the same prime to divide both, contradicting coprimality.','For shifted or scaled expressions, assume rationality and isolate a square root already proved irrational.','The resulting ratio of integers contradicts that known irrationality.']))
]
NOTE=topic('1.3',BLOCKS,[
 ('definition','Irrational versus rational','irrational-definition','A nonzero integer denominator is part of a rational representation.'),
 ('prime-divisibility','Prime divisibility of squares','prime-square-theorem','Use the prime hypothesis and unique factorisation.'),
 ('contradiction','Lowest terms in square-root proofs','sqrt-two-proof','The forced common prime contradicts the initial coprimality.'),
 ('transformations','Rational shifts and nonzero rational scales','rational-irrational-rules','Isolate a known irrational to expose the contradiction.')],
 ['Rationals and irrationals together form the real numbers.',r'An irrational number has no representation $\dfrac{p}{q}$ with integers $p,q$ and $q\ne0$.','If prime $p$ divides $a^2$, then $p$ divides $a$.',r'The proofs for $\sqrt2$ and $\sqrt3$ contradict a lowest-terms rational representation.','A rational shift of an irrational remains irrational.','A nonzero rational multiple or divisor preserves irrationality.',r'$5-\sqrt3$ and $3\sqrt2$ are irrational by isolating known irrational square roots.','The reader-note three-number identities include pairwise HCFs or pairwise LCMs.'])
