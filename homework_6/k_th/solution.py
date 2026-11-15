"""K-й по величине элемент через quickselect"""


def partition(values: list[int], left: int, right: int) -> tuple[int, int]:
    pivot = values[(left + right) // 2]
    lower = current = left
    upper = right
    while current < upper:
        if values[current] < pivot:
            values[lower], values[current] = values[current], values[lower]
            lower += 1
            current += 1
        elif values[current] > pivot:
            upper -= 1
            values[current], values[upper] = values[upper], values[current]
        else:
            current += 1
    return lower, upper


def kth_largest(nums: list[int], k: int) -> int:
    if not 1 <= k <= len(nums):
        raise ValueError("k must be between 1 and len(nums)")
    values = nums.copy()
    target = len(values) - k
    left, right = 0, len(values)
    while right - left > 1:
        lower, upper = partition(values, left, right)
        if target < lower:
            right = lower
        elif target >= upper:
            left = upper
        else:
            return values[target]
    return values[left]


def main() -> None:
    nums = [int(value) for value in input().split()]
    k = int(input())
    print(kth_largest(nums, k))


if __name__ == "__main__":
    main()
