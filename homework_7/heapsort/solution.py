"""Сортировка кучей на месте."""


def _sift_down(arr: list[int], index: int, size: int) -> None:
    while 2 * index + 1 < size:
        child = 2 * index + 1
        right = child + 1
        if right < size and arr[right] > arr[child]:
            child = right
        if arr[index] >= arr[child]:
            return
        arr[index], arr[child] = arr[child], arr[index]
        index = child


def heapsort(arr: list[int]) -> list[int]:
    size = len(arr)
    for index in range(size // 2 - 1, -1, -1):
        _sift_down(arr, index, size)

    for end in range(size - 1, 0, -1):
        arr[0], arr[end] = arr[end], arr[0]
        _sift_down(arr, 0, end)
    return arr


def main() -> None:
    arr = [int(value) for value in input().split()]
    print(heapsort(arr))


if __name__ == "__main__":
    main()
