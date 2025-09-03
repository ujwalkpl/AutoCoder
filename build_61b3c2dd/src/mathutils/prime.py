<code>
"""Prime number related functions."""

from typing import List


def is_prime(n: int) -> bool:
    """
    Check if a number is prime.
    
    Args:
        n: Integer to check
        
    Returns:
        True if n is prime, False otherwise
        
    Raises:
        ValueError: If n is less than 2
    """
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    
    # Check divisibility up to sqrt(n)
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    
    return True


def prime_factors(n: int) -> List[int]:
    """
    Find all prime factors of a number.
    
    Args:
        n: Integer to factorize
        
    Returns:
        List of prime factors
        
    Raises:
        ValueError: If n is less than 2
    """
    if n < 2:
        raise ValueError("Number must be at least 2")
    
    factors = []
    # Factor out 2s
    while n % 2 == 0:
        factors.append(2)
        n //= 2
    
    # Factor out odd primes
    factor = 3
    while factor * factor <= n:
        if n % factor == 0:
            factors.append(factor)
            n //= factor
        else:
            factor += 2
    
    # If remaining number is prime > 2
    if n > 1:
        factors.append(n)
    
    return factors
