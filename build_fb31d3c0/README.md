<code>
# mathutils

A small math utilities package with gcd/lcm and prime functions.

## Installation

```bash
pip install .
```

## Usage

```python
from mathutils import gcd, lcm, is_prime, prime_factors

# Greatest Common Divisor
print(gcd(48, 18))  # Output: 6

# Least Common Multiple  
print(lcm(12, 15))  # Output: 60

# Prime checking
print(is_prime(17))  # Output: True
print(is_prime(15))  # Output: False

# Prime factorization
print(prime_factors(84))  # Output: [2, 2, 3, 7]
```
