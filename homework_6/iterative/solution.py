"""Итеративные mergesort и quicksort"""


def merge(
    values: list[int], buffer: list[int], left: int, middle: int, right: int
) -> None:
    i, j, write = left, middle, left
    while i < middle and j < right:
        if values[i] <= values[j]:
            buffer[write] = values[i]
            i += 1
        else:
            buffer[write] = values[j]
            j += 1
        write += 1
    while i < middle:
        buffer[write] = values[i]
        i += 1
        write += 1
    while j < right:
        buffer[write] = values[j]
        j += 1
        write += 1
    for index in range(left, right):
        values[index] = buffer[index]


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


def merge_sort(nums: list[int]) -> list[int]:
    values = nums.copy()
    size = len(values)
    buffer = [0] * size
    width = 1
    while width < size:
        for left in range(0, size, 2 * width):
            middle = min(left + width, size)
            right = min(left + 2 * width, size)
            merge(values, buffer, left, middle, right)
        width *= 2
    return values


def quick_sort(nums: list[int]) -> list[int]:
    values = nums.copy()
    stack = [(0, len(values))]
    while stack:
        left, right = stack.pop()
        if right - left < 2:
            continue
        lower, upper = partition(values, left, right)
        smaller, larger = (left, lower), (upper, right)
        if lower - left >= right - upper:
            smaller, larger = larger, smaller
        # LIFO, то есть меньший диапазон будет извлечён первым
        if larger[1] - larger[0] > 1:
            stack.append(larger)
        if smaller[1] - smaller[0] > 1:
            stack.append(smaller)
    return values


def main() -> None:
    nums = [int(value) for value in input().split()]
    print("mergesort:", merge_sort(nums))
    print("quicksort:", quick_sort(nums))


if __name__ == "__main__":
    main()
