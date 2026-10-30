from author import *

BLOCKS=[
 P('building-from-primes','Multiplying primes produces integers, and a prime may be used repeatedly. There are infinitely many primes. The central question is whether every composite integer can be built from primes, and whether its prime factors are determined uniquely.'),
 T('prime-products',['Prime product','Integer'],[
 [r'$7\times11\times23$','1771'],[r'$3\times7\times11\times23$','5313'],[r'$2\times3\times7\times11\times23$','10626'],[r'$2^3\times3\times7^3$','8232'],[r'$2^2\times3\times7\times11\times23$','21252']],title='Building integers, with repeated prime factors allowed'),
 P('factor-tree-idea',r'A **factor tree** starts from an integer and splits it into factors, continuing until the factors are prime. For $32760$, the repeated prime factors gather into $2^3\times3^2\times5\times7\times13$. Different splits can produce the same collection of primes; a tree is a method of finding factors, not a new factorisation rule.'),
 EX('factor-32760','Factor $32760$ into primes, following successive divisions.',[
 r'$32760=2\times16380$.',r'$16380=2\times8190$ and $8190=2\times4095$.',r'$4095=3\times1365$ and $1365=3\times455$.',r'$455=5\times91$ and $91=7\times13$.',r'The prime leaves are $2,2,2,3,3,5,7,13$, giving $32760=2^3\times3^2\times5\times7\times13$.'],
 play=[None,None,None,None,{'tool':'factor_tree','params':{'n':32760,'split':'smallest'},'in':'32760','out':r'$2^3\times3^2\times5\times7\times13$'}]),
 D('fundamental-theorem','Theorem 1.1: Fundamental Theorem of Arithmetic','Every composite number can be expressed as a product of primes, and this factorisation is unique, apart from the order in which the prime factors occur.',quick='Existence: every composite factors into primes. Uniqueness: only the order may differ.'),
 P('uniqueness-meaning',r'The products $2\times3\times5\times7$ and $3\times5\times7\times2$ are the same prime factorisation, because they contain the same primes with the same multiplicities. Sorting primes in nondecreasing order removes the remaining freedom of ordering. Repeated occurrences of a prime can then be combined as a power.'),
 FX('prime-power-form','An ordered prime representation',r'x=p_1\times p_2\times\dots\times p_n,\qquad p_1\le p_2\le\dots\le p_n','Order the prime factors, then collect repeated factors into powers.'),
 EX('factor-123456789','Verify the stated prime factorisation of $123456789$.',[
 r'$3607\times3803=13717421$ and $3^2\times13717421=123456789$.',
 r'To check that $3607$ and $3803$ are prime, test prime divisors no greater than their square roots. If a composite is a product of two factors, at least one factor is no greater than its square root.',
 r'For $3607$, the prime candidates are $2,3,5,7,11,13,17,19,23$ and $29,31,37,41,43,47,53,59$; none divides it.',
 r'For $3803$, test the same candidates and also $61$; none divides it.',
 r'Therefore $123456789=3^2\times3607\times3803$, with the primes in nondecreasing order.'],
 play=[None,None,None,None,{'tool':'factor_tree','params':{'n':123456789,'split':'smallest'},'in':'123456789','out':r'$3^2\times3607\times3803$'}]),
 P('historical-note','An equivalent result occurs in **Euclid’s Elements, Book IX, Proposition 14**. The first correct proof is credited to **Carl Friedrich Gauss (1777–1855)** in **Disquisitiones Arithmeticae**. Gauss is historically known by the epithet “Prince of Mathematicians”.'),
 EX('example-1','Example 1: can $4^n$ end in zero for a natural number $n$?',[
 'A number ending in zero is divisible by five.',r'But $4^n=(2^2)^n=2^{2n}$ has only the prime factor 2.',
 'Uniqueness of prime factorisation prevents a factor 5 from appearing in that number. Therefore it cannot end in zero.'],
 play=[None,{'tool':'factor_tree','params':{'n':4},'in':'4','out':r'$2^2$'},None]),
 D('hcf-definition','HCF from prime factors','The HCF is obtained by taking the smallest power of each prime common to all the given numbers and multiplying these powers.',quick='HCF: common primes with their smallest exponents.'),
 D('lcm-definition','LCM from prime factors','The LCM is obtained by taking the greatest power of every prime occurring in the given numbers and multiplying these powers.',quick='LCM: every occurring prime with its greatest exponent.'),
 EX('example-2','Example 2: find the HCF and LCM of 6 and 20.',[
 r'$6=2\times3$ and $20=2^2\times5$.',r'The only common prime is 2, with smaller exponent 1, so $\operatorname{HCF}(6,20)=2$.',
 r'The greatest required powers are $2^2,3,5$, so $\operatorname{LCM}(6,20)=2^2\times3\times5=60$.'],
 play=[[{'tool':'factor_tree','params':{'n':6},'in':'6','out':r'$2\times3$'},{'tool':'factor_tree','params':{'n':20},'in':'20','out':r'$2^2\times5$'}],{'tool':'hcf_lcm','params':{'a':6,'b':20},'out':r'$\operatorname{HCF}(6,20)=2$'},None]),
 FX('two-number-identity','HCF–LCM identity for two positive integers',r'\operatorname{HCF}(a,b)\times\operatorname{LCM}(a,b)=a\times b','For two positive integers, HCF times LCM equals their product.'),
 P('identity-check',r'For 6 and 20, the identity gives $2\times60=6\times20=120$. Once the HCF of two positive integers is known, divide their product by that HCF to obtain the LCM.'),
 EX('example-3','Example 3: find the HCF of 96 and 404, then find their LCM.',[
 r'$96=2^5\times3$ and $404=2^2\times101$.',r'The shared prime is 2 and the smaller exponent is 2, so $\operatorname{HCF}(96,404)=2^2=4$.',
 r'$96\times404=38784$.',r'$\operatorname{LCM}(96,404)=\dfrac{38784}{4}=9696$.'],
 play=[[{'tool':'factor_tree','params':{'n':96},'in':'96','out':r'$2^5\times3$'},{'tool':'factor_tree','params':{'n':404},'in':'404','out':r'$2^2\times101$'}],{'tool':'hcf_lcm','params':{'a':96,'b':404},'out':r'$2^2=4$'},None,{'eq':'4L = 38784','solve':'L','in':'38784','out':'$9696$'}]),
 EX('example-4','Example 4: find the HCF and LCM of 6, 72 and 120.',[
 r'$6=2\times3$, $72=2^3\times3^2$, and $120=2^3\times3\times5$.',
 r'The common primes with their smallest exponents give $\operatorname{HCF}(6,72,120)=2\times3=6$.',
 r'The greatest powers of all occurring primes give $\operatorname{LCM}(6,72,120)=2^3\times3^2\times5=360$.',
 r'Here $6\times72\times120=51840$, whereas $6\times360=2160$. The two-number product identity cannot be applied automatically to three numbers.'],
 play=[[{'tool':'factor_tree','params':{'n':6},'in':'6','out':r'$2\times3$'},{'tool':'factor_tree','params':{'n':72},'in':'72','out':r'$2^3\times3^2$'},{'tool':'factor_tree','params':{'n':120},'in':'120','out':r'$2^3\times3\times5$'}],{'tool':'hcf_lcm','params':{'a':6,'b':72,'c':120},'out':r'$2\times3=6$'},None,None]),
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
