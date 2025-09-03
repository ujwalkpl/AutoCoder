<code>
# mathutils

Math utilities for gcd, lcm, and prime operations.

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
print(is_prime(17))          # Output: True
print(is_prime(15))          # Output: False
print(prime_factors(60))     # Output: [2, 2, 3, 5]
```

## Running Tests

```bash
pytest
```
