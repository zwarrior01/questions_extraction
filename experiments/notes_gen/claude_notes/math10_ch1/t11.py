from author import *

BLOCKS=[
 P('real-number-route','**Real numbers** are revisited through two connected ideas: factoring integers into primes and proving that certain numbers are irrational. Prime factorisation describes how composite integers are built. Its uniqueness then supports divisibility arguments used in irrationality proofs.'),
 D('prime-factorisation-intro','Prime factorisation','Prime factorisation expresses a composite integer as a product of primes, uniquely except for the order of those factors.',quick='A composite integer has one prime factorisation, apart from factor order.'),
 D('division-with-remainder','Euclidean division',r'Dividing a positive integer $a$ by a positive integer $b$ gives a whole-number quotient $q$ and a remainder $r$:',latex=r'a=bq+r,\quad\text{with } 0\le r<b',quick='The remainder is nonnegative and smaller than the positive divisor.'),
 P('division-meaning','The quotient counts complete groups of the divisor, and the remainder is what is left. A remainder equal to or larger than the divisor would allow another complete group, so it would not be the final remainder. Euclid’s algorithm is mentioned here as an application of this division idea.'),
 L('chapter-map',['Use prime factors to represent composite integers and find HCF and LCM.',r'Use prime divisibility of squares to prove the irrationality of $\sqrt2$ and $\sqrt3$.',r'Recognise $\sqrt5$ as another irrationality application mentioned in the preview.','Recognise the previewed connection between denominator factors and rational decimal expansions.'],title='Connections in the chapter'),
 P('preview-boundary','The developed sections below concern the Fundamental Theorem of Arithmetic and irrational numbers. The Euclid-algorithm and decimal-expansion ideas are introductory connections here; no separate algorithm or denominator-classification procedure is needed for the arguments that follow.'),
 CHK('check-introduction',[
 ('For positive divisor $b$, what condition must a final remainder satisfy?',[r'$0\le r<b$','$r>b$','$r=b$','$r<0$'],0,'The remainder is nonnegative and too small to contain another complete group of the divisor.'),
 ('What does uniqueness of prime factorisation allow?',['Different prime collections for the same integer','Only one possible factor-tree shape','The same prime factors in a different order','A composite integer without any prime factor'],2,'The factor order may change, but the prime factors and their multiplicities do not.')],
 ('Explain how the chapter’s two principal ideas are connected.', ['Prime factorisation expresses composite integers as products of primes.','The factors are unique except for their order.','This uniqueness yields divisibility information about squares.','Divisibility is then used to obtain contradictions in irrationality proofs.']))
]
NOTE=topic('1.1',BLOCKS,[
 ('factorisation','Prime factorisation and uniqueness','prime-factorisation-intro','Changing factor order does not change the prime factorisation.'),
 ('remainder','Remainder bounds','division-with-remainder','Check that the remainder is at least zero and smaller than the divisor.'),
 ('connections','Factorisation and irrationality','real-number-route','Follow prime factors into the divisibility arguments.')],
 ['Prime factorisation expresses a composite integer as a product of primes.','The prime factors are unique apart from their order.',r'Division by a positive integer leaves a remainder satisfying $0\le r<b$.','Prime-factor arguments support proofs about irrational numbers.','Euclid’s algorithm and rational decimals are previewed connections here.'])
