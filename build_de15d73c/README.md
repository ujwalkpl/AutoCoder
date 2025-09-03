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

# GCD and LCM examples
print(gcd(48, 18))  # Output: 6
print(lcm(4, 6))    # Output: 12

# Prime examples
print(is_prime(7))           # Output: True
print(is_prime(9))           # Output: False
print(prime_factors(12))     # Output: [2, 2, 3]
print(prime_factors(17))     # Output: [17]
```

## Running Tests

```bash
pytest
```
</code>
