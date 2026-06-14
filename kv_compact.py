#!/usr/bin/env python3
"""
KV-Cache Compaction Stub for P40 VRAM Defrag & KV-Cache Optimizer

This module provides a function to simulate compaction of a key-value (KV) cache
by merging adjacent free blocks in a simulated memory pool.
"""

from typing import List, Dict, Any, Optional


def kv_compact(cache_blocks: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Compact the KV cache by merging adjacent free blocks.

    This function simulates a memory pool where each block represents a portion
    of the KV cache. Free blocks that are adjacent in the memory pool are merged
    into a single larger free block to reduce external fragmentation.

    Parameters:
        cache_blocks (List[Dict[str, Any]]): List of cache blocks. Each block is a
            dictionary with the following keys:
                - 'offset' (int): Starting offset of the block in the memory pool.
                - 'size' (int): Size of the block in bytes (or arbitrary units).
                - 'free' (bool): True if the block is free, False if allocated.
                - 'key' (Optional[Any]): Identifier for the cached item if allocated;
                    None or absent if free.

    Returns:
        List[Dict[str, Any]]: New list of cache blocks after compaction, sorted by
            offset. Allocated blocks remain in their original order and position;
            only free blocks are merged.

    Example:
        >>> blocks = [
        ...     {'offset': 0, 'size': 100, 'free': False, 'key': 'layer_0_k'},
        ...     {'offset': 100, 'size': 50, 'free': True, 'key': None},
        ...     {'offset': 150, 'size': 50, 'free': True, 'key': None},
        ...     {'offset': 200, 'size': 100, 'free': False, 'key': 'layer_0_v'},
        ... ]
        >>> kv_compact(blocks)
        [{'offset': 0, 'size': 100, 'free': False, 'key': 'layer_0_k'},
         {'offset': 100, 'size': 100, 'free': True, 'key': None},
         {'offset': 200, 'size': 100, 'free': False, 'key': 'layer_0_v'}]
    """
    if not cache_blocks:
        return []

    # Sort blocks by offset to ensure correct ordering
    sorted_blocks = sorted(cache_blocks, key=lambda x: x['offset'])

    compacted: List[Dict[str, Any]] = []
    i = 0
    n = len(sorted_blocks)

    while i < n:
        current = sorted_blocks[i]
        if current['free']:
            # Merge all consecutive free blocks starting at i
            j = i
            total_size = 0
            start_offset = current['offset']
            while j < n and sorted_blocks[j]['free']:
                total_size += sorted_blocks[j]['size']
                j += 1
            # Create a merged free block
            merged_block = {
                'offset': start_offset,
                'size': total_size,
                'free': True,
                'key': None  # free blocks have no key
            }
            compacted.append(merged_block)
            i = j  # Skip the merged blocks
        else:
            # Allocated block: keep as-is
            compacted.append(current)
            i += 1

    return compacted


def _generate_dummy_cache(
    num_blocks: int = 10,
    max_size: int = 100,
    seed: int = 42
) -> List[Dict[str, Any]]:
    """
    Generate a dummy cache block list for testing.

    Parameters:
        num_blocks (int): Number of blocks to generate.
        max_size (int): Maximum size of a block.
        seed (int): Random seed for reproducibility.

    Returns:
        List[Dict[str, Any]]: A list of cache blocks with random allocation/free
            status and sizes.
    """
    import random
    random.seed(seed)

    blocks: List[Dict[str, Any]] = []
    offset = 0
    for i in range(num_blocks):
        size = random.randint(10, max_size)
        is_free = random.choice([True, False])
        key = f"block_{i}" if not is_free else None
        blocks.append({
            'offset': offset,
            'size': size,
            'free': is_free,
            'key': key
        })
        offset += size
    return blocks


def _print_cache(blocks: List[Dict[str, Any]], title: str = "Cache") -> None:
    """
    Helper to print cache blocks in a readable format.

    Parameters:
        blocks (List[Dict[str, Any]]): Cache blocks to print.
        title (str): Title to display.
    """
    print(f"\n{title}:")
    print("-" * 50)
    for b in blocks:
        status = "FREE" if b['free'] else f"ALLOCATED (key={b['key']})"
        print(f"Offset: {b['offset']:>4}, Size: {b['size']:>4}, {status}")
    print("-" * 50)


if __name__ == "__main__":
    # Unit tests with dummy data
    print("Running unit tests for kv_compact...")

    # Test 1: Simple case with two adjacent free blocks
    test1 = [
        {'offset': 0, 'size': 100, 'free': False, 'key': 'A'},
        {'offset': 100, 'size': 50, 'free': True, 'key': None},
        {'offset': 150, 'size': 50, 'free': True, 'key': None},
        {'offset': 200, 'size': 100, 'free': False, 'key': 'B'},
    ]
    expected1 = [
        {'offset': 0, 'size': 100, 'free': False, 'key': 'A'},
        {'offset': 100, 'size': 100, 'free': True, 'key': None},
        {'offset': 200, 'size': 100, 'free': False, 'key': 'B'},
    ]
    result1 = kv_compact(test1)
    assert result1 == expected1, f"Test 1 failed: got {result1}, expected {expected1}"
    print("✓ Test 1 passed: merged adjacent free blocks")

    # Test 2: No free blocks (should return same list)
    test2 = [
        {'offset': 0, 'size': 50, 'free': False, 'key': 'X'},
        {'offset': 50, 'size': 50, 'free': False, 'key': 'Y'},
    ]
    result2 = kv_compact(test2)
    assert result2 == test2, f"Test 2 failed: got {result2}, expected {test2}"
    print("✓ Test 2 passed: no free blocks")

    # Test 3: All free blocks (should merge into one)
    test3 = [
        {'offset': 0, 'size': 30, 'free': True, 'key': None},
        {'offset': 30, 'size': 20, 'free': True, 'key': None},
        {'offset': 50, 'size': 50, 'free': True, 'key': None},
    ]
    expected3 = [
        {'offset': 0, 'size': 100, 'free': True, 'key': None},
    ]
    result3 = kv_compact(test3)
    assert result3 == expected3, f"Test 3 failed: got {result3}, expected {expected3}"
    print("✓ Test 3 passed: all free blocks merged")

    # Test 4: Empty list
    test4: List[Dict[str, Any]] = []
    result4 = kv_compact(test4)
    assert result4 == [], f"Test 4 failed: got {result4}, expected []"
    print("✓ Test 4 passed: empty list")

    # Test 5: Random dummy cache
    dummy = _generate_dummy_cache(num_blocks=20, max_size=30, seed=123)
    print("\nGenerated dummy cache:")
    _print_cache(dummy, "Before compaction")
    compacted_dummy = kv_compact(dummy)
    print("\nCompacted cache:")
    _print_cache(compacted_dummy, "After compaction")

    # Verify that allocated blocks are preserved in order and offset
    # Extract allocated blocks from before and after
    alloc_before = [b for b in dummy if not b['free']]
    alloc_after = [b for b in compacted_dummy if not b['free']]
    assert alloc_before == alloc_after, "Allocated blocks changed after compaction"
    print("✓ Test 5 passed: allocated blocks preserved")

    # Verify that total free size is conserved
    free_before = sum(b['size'] for b in dummy if b['free'])
    free_after = sum(b['size'] for b in compacted_dummy if b['free'])
    assert free_before == free_after, "Total free size not conserved"
    print("✓ Test 5 passed: total free size conserved")

    print("\nAll tests passed!")