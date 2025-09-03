<code>
"""Prime number related functions."""


def is_prime(n: int) -> bool:
    """Check if a number is prime.
    
    Args:
        n: Integer to check
        
    Returns:
        True if n is prime, False otherwise
    """
    if n < 2:
        return False
    if n == 2:
        return True
    if n % 2 == 0:
        return False
    
    # Check odd divisors up to sqrt(n)
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    
    return True


def prime_factors(n: int) -> list[int]:
    """Find all prime factors of a number.
    
    Args:
        n: Integer to factorize
        
    Returns:
        List of prime factors in ascending order
    """
    if n < 2:
        return []
    
    factors = []
    
    # Factor out 2s
    while n % 2 == 0:
        factors.append(2)
        n //= 2
    
    # Factor out odd primes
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
