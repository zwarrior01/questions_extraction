from author import *
from examples import EXAMPLES

BLOCKS=[
 P('building-from-primes','Multiplying primes produces integers, and a prime may be used repeatedly. There are infinitely many primes. The central question is whether every composite integer can be built from primes, and whether its prime factors are determined uniquely.'),
 T('prime-products',['Prime product','Integer'],[
 [r'$7\times11\times23$','1771'],[r'$3\times7\times11\times23$','5313'],[r'$2\times3\times7\times11\times23$','10626'],[r'$2^3\times3\times7^3$','8232'],[r'$2^2\times3\times7\times11\times23$','21252']],title='Building integers, with repeated prime factors allowed'),
 P('factor-tree-idea',r'A **factor tree** starts from an integer and splits it into factors, continuing until the factors are prime. For $32760$, the repeated prime factors gather into $2^3\times3^2\times5\times7\times13$. Different splits can produce the same collection of primes; a tree is a method of finding factors, not a new factorisation rule.'),
 EXS('factor-32760', 'RNEX', 1, EXAMPLES['factor-32760']),
 D('fundamental-theorem','Theorem 1.1: Fundamental Theorem of Arithmetic','Every composite number can be expressed as a product of primes, and this factorisation is unique, apart from the order in which the prime factors occur.',quick='Existence: every composite factors into primes. Uniqueness: only the order may differ.'),
 P('uniqueness-meaning',r'The products $2\times3\times5\times7$ and $3\times5\times7\times2$ are the same prime factorisation, because they contain the same primes with the same multiplicities. Sorting primes in nondecreasing order removes the remaining freedom of ordering. Repeated occurrences of a prime can then be combined as a power.'),
 FX('prime-power-form','An ordered prime representation',r'x=p_1\times p_2\times\dots\times p_n,\qquad p_1\le p_2\le\dots\le p_n','Order the prime factors, then collect repeated factors into powers.'),
 EXS('factor-123456789', 'RNEX', 2, EXAMPLES['factor-123456789']),
 P('historical-note','An equivalent result occurs in **Euclid’s Elements, Book IX, Proposition 14**. The first correct proof is credited to **Carl Friedrich Gauss (1777–1855)** in **Disquisitiones Arithmeticae**. Gauss is historically known by the epithet “Prince of Mathematicians”.'),
 EXS('example-1', 'RNEX', 3, EXAMPLES['example-1']),
 D('hcf-definition','HCF from prime factors','The HCF is obtained by taking the smallest power of each prime common to all the given numbers and multiplying these powers.',quick='HCF: common primes with their smallest exponents.'),
 D('lcm-definition','LCM from prime factors','The LCM is obtained by taking the greatest power of every prime occurring in the given numbers and multiplying these powers.',quick='LCM: every occurring prime with its greatest exponent.'),
 EXS('example-2', 'RNEX', 4, EXAMPLES['example-2']),
 FX('two-number-identity','HCF–LCM identity for two positive integers',r'\operatorname{HCF}(a,b)\times\operatorname{LCM}(a,b)=a\times b','For two positive integers, HCF times LCM equals their product.'),
 P('identity-check',r'For 6 and 20, the identity gives $2\times60=6\times20=120$. Once the HCF of two positive integers is known, divide their product by that HCF to obtain the LCM.'),
 EXS('example-3', 'RNEX', 5, EXAMPLES['example-3']),
 EXS('example-4', 'RNEX', 6, EXAMPLES['example-4']),
 T('hcf-lcm-comparison',['Decision','HCF','LCM'],[['Which primes?','Only those common to every number','Every prime appearing in any number'],['Which exponent?','Smallest among the given numbers','Greatest among the given numbers'],['Example: 6 and 20','2','60'],['Example: 6, 72 and 120','6','360']],title='Choose the primes and their powers separately'),
 TRAP('triple-product-trap',r'Using $\operatorname{HCF}\times\operatorname{LCM}$ as the product of three numbers is not a general rule. Example 4 gives different products. This does not mean equality is impossible for every triple; it means the two-number identity is not universal for triples.',quick='The familiar product identity is universal for two positive integers, not for three.'),
 CHK('check-factorisation',[
 ('For HCF, which exponents of the common prime factors are used?',['The greatest exponents','The smallest exponents','The sum of all exponents','Only exponents equal to 2'],1,'The HCF must divide every number, so each common prime is limited by its smallest available exponent.'),
 ('Why can $4^n$ not end in zero?',['Every power ends in 4','It is odd','It contains a prime factor 5','Its prime factorisation contains only 2'],3,'A final zero requires a factor 5, which cannot occur in the prime factorisation of $2^{2n}$.')],
 ('Explain how unique prime factorisation is used in finding HCF and LCM.', ['Write every given integer as a product of prime powers.','The HCF uses common primes with their smallest exponents.','The LCM uses all occurring primes with their greatest exponents.','For two positive integers, the HCF–LCM product equals the product of the numbers; do not assume this universally for triples.']))
]
NOTE=topic('1.2',BLOCKS,[
 ('uniqueness','Existence and uniqueness of prime factors','fundamental-theorem','Tree shape and factor order may differ, but prime factors and multiplicities cannot.'),
 ('powers','Prime powers and a final zero','example-1','Check whether prime factor 5 can occur.'),
 ('hcf-lcm','Smallest versus greatest exponents','hcf-lcm-comparison','Use common primes for HCF and all appearing primes for LCM.'),
 ('identity','Scope of the two-number identity','two-number-identity','Use the product identity for two positive integers, not as a general triple rule.')],
 ['Every composite integer is a product of primes, uniquely apart from order.','Ordered prime factors can be collected into a unique prime-power representation.',r'$32760=2^3\times3^2\times5\times7\times13$.','$4^n=2^{2n}$ has no prime factor 5 and cannot end in zero.','HCF uses common primes with their smallest exponents.','LCM uses every occurring prime with its greatest exponent.','For two positive integers, HCF × LCM equals their product.','For three numbers, compute from prime powers rather than assuming the same product identity.'])
