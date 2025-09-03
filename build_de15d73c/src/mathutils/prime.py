<code>
"""
Prime number related functions.
"""

from typing import List


def is_prime(n: int) -> bool:
    """
    Check if a number is prime.
    
    Args:
        n: Integer to check
    
    Returns:
        True if n is prime, False otherwise
    
    Examples:
        >>> is_prime(7)
        True
        >>> is_prime(9)
        False
        >>> is_prime(1)
        False
    """
    if n <= 1:
        return False
    if n <= 3:
        return True
    if n % 2 == 0 or n % 3 == 0:
        return False
    
    i = 5
    while i * i <= n:
        if n % i == 0 or n % (i + 2) == 0:
            return False
        i += 6
    return True


def prime_factors(n: int) -> List[int]:
    """
    Find all prime factors of a number.
    
    Args:
        n: Integer to factorize
    
    Returns:
        List of prime factors
    
    Examples:
        >>> prime_factors(12)
        [2, 2, 3]
        >>> prime_factors(17)
        [17]
        >>> prime_factors(1)
        []
    """
    if n <= 1:
        return []
    
    factors = []
    # Factor out 2s
    while n % 2 == 0:
        factors.append(2)
        n //= 2
    
    # Factor out odd numbers
    f = 3
    while f * f <= n:
        if n % f == 0:
            factors.append(f)
            n //= f
        else:
            f += 2
    
    if n > 1:
        factors.append(n)
    
    return factors
</code>
