"""Два способа построить минимальную кучу."""


def _sift_up(arr: list[int], index: int) -> None:
    while index > 0:
        parent = (index - 1) // 2
        if arr[parent] <= arr[index]:
            return
        arr[parent], arr[index] = arr[index], arr[parent]
        index = parent


def _sift_down(arr: list[int], index: int) -> None:
    while 2 * index + 1 < len(arr):
        child = 2 * index + 1
        right = child + 1
        if right < len(arr) and arr[right] < arr[child]:
            child = right
        if arr[index] <= arr[child]:
            return
        arr[index], arr[child] = arr[child], arr[index]
        index = child


def makeheap_n_log_n(arr: list[int]) -> list[int]:
    for index in range(1, len(arr)):
        _sift_up(arr, index)
    return arr


def makeheap(arr: list[int]) -> list[int]:
    for index in range(len(arr) // 2 - 1, -1, -1):
        _sift_down(arr, index)
    return arr


def main() -> None:
    arr = [int(value) for value in input().split()]
    print("makeheap_n_log_n:", makeheap_n_log_n(arr.copy()))
    print("makeheap:", makeheap(arr))


if __name__ == "__main__":
    main()
