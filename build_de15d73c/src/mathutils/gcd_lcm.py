<code>
"""
Greatest Common Divisor and Least Common Multiple functions.
"""

from typing import List


def gcd(a: int, b: int) -> int:
    """
    Compute the greatest common divisor of two integers.
    
    Args:
        a: First integer
        b: Second integer
    
    Returns:
        Greatest common divisor of a and b
    
    Examples:
        >>> gcd(48, 18)
        6
        >>> gcd(17, 13)
        1
    """
    while b:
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
    
    Examples:
        >>> lcm(4, 6)
        12
        >>> lcm(5, 7)
        35
    """
    if a == 0 or b == 0:
        return 0
    return abs(a * b) // gcd(a, b)


def lcm_multiple(numbers: List[int]) -> int:
    """
    Compute the least common multiple of multiple integers.
    
    Args:
        numbers: List of integers
    
    Returns:
        Least common multiple of all numbers
    
    Examples:
        >>> lcm_multiple([2, 3, 4])
        12
        >>> lcm_multiple([3, 5, 7])
        105
    """
    if not numbers:
        return 0
    
    result = numbers[0]
    for num in numbers[1:]:
        result = lcm(result, num)
    return result
</code>
