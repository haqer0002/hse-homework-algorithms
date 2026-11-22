"""K-й по величине элемент с минимальной кучей."""

import argparse
import heapq


def _sift_down(heap: list[int], index: int) -> None:
    while 2 * index + 1 < len(heap):
        child = 2 * index + 1
        right = child + 1
        if right < len(heap) and heap[right] < heap[child]:
            child = right
        if heap[index] <= heap[child]:
            return
        heap[index], heap[child] = heap[child], heap[index]
        index = child


def kth_largest(nums: list[int], k: int) -> int:
    if not 1 <= k <= len(nums):
        raise ValueError("k must be between 1 and len(nums)")

    heap = nums[:k]
    for index in range(k // 2 - 1, -1, -1):
        _sift_down(heap, index)

    for index in range(k, len(nums)):
        value = nums[index]
        if value > heap[0]:
            heap[0] = value
            _sift_down(heap, 0)
    return heap[0]


def kth_largest_heapq(nums: list[int], k: int) -> int:
    if not 1 <= k <= len(nums):
        raise ValueError("k must be between 1 and len(nums)")

    heap = nums[:k]
    heapq.heapify(heap)
    for index in range(k, len(nums)):
        value = nums[index]
        if value > heap[0]:
            heapq.heapreplace(heap, value)
    return heap[0]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--heapq", action="store_true", help="использовать heapq")
    args = parser.parse_args()
    nums = [int(value) for value in input().split()]
    k = int(input())
    solve = kth_largest_heapq if args.heapq else kth_largest
    print(solve(nums, k))


if __name__ == "__main__":
    main()
