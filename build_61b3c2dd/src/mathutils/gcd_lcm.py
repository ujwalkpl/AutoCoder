<code>
"""Greatest Common Divisor and Least Common Multiple functions."""

from typing import List


def gcd(a: int, b: int) -> int:
    """
    Compute the greatest common divisor of two integers.
    
    Args:
        a: First integer
        b: Second integer
        
    Returns:
        Greatest common divisor of a and b
    """
    while b != 0:
        a, b = b, a % b
    return abs(a)


def lcm(a: int, b: int) -> int:
    """
    Compute the least common multiple of two integers.
    
    Args:
        a: First integer
        b: Second integer
        
    Returns:
        Least common multiple of a and b
        
    Raises:
        ValueError: If both a and b are zero
    """
    if a == 0 and b == 0:
        raise ValueError("LCM is undefined for (0, 0)")
    return abs(a * b) // gcd(a, b)


def lcm_multiple(numbers: List[int]) -> int:
    """
    Compute the least common multiple of multiple integers.
    
    Args:
        numbers: List of integers
        
    Returns:
        Least common multiple of all numbers
        
    Raises:
        ValueError: If list is empty or all numbers are zero
    """
    if not numbers:
        raise ValueError("List cannot be empty")
    
    result = numbers[0]
    for num in numbers[1:]:
        result = lcm(result, num)
    return result
