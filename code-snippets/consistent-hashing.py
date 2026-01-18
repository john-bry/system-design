"""
Consistent Hashing Implementation

Used for: Distributed caching, load balancing, database sharding
Key benefit: Adding/removing nodes only affects K/N keys (K=keys, N=nodes)

Time complexity:
- Add node: O(K * log(N)) where K = virtual nodes
- Remove node: O(K * log(N))
- Get node: O(log(N * K))

Space complexity: O(N * K) for the ring
"""

import hashlib
from bisect import bisect_right
from typing import Optional


class ConsistentHash:
    """
    Consistent hashing with virtual nodes for better distribution.

    Example:
        ch = ConsistentHash(virtual_nodes=150)
        ch.add_node("server1")
        ch.add_node("server2")
        ch.add_node("server3")

        # Get node for a key
        node = ch.get_node("user:12345")  # Returns one of the servers

        # Adding a new node only redistributes ~1/N of keys
        ch.add_node("server4")
    """

    def __init__(self, virtual_nodes: int = 150):
        """
        Initialize consistent hash ring.

        Args:
            virtual_nodes: Number of virtual nodes per physical node.
                          Higher = better distribution, more memory.
                          150 is a good default (used by Cassandra).
        """
        self.virtual_nodes = virtual_nodes
        self.ring: list[int] = []  # Sorted list of hash positions
        self.ring_map: dict[int, str] = {}  # Hash position -> node name
        self.nodes: set[str] = set()  # Physical nodes

    def _hash(self, key: str) -> int:
        """Generate a hash value for a key using MD5."""
        return int(hashlib.md5(key.encode()).hexdigest(), 16)

    def add_node(self, node: str) -> None:
        """
        Add a node to the hash ring.

        Creates virtual_nodes positions on the ring for this node.
        """
        if node in self.nodes:
            return

        self.nodes.add(node)

        for i in range(self.virtual_nodes):
            # Create virtual node key: "node:0", "node:1", etc.
            virtual_key = f"{node}:{i}"
            hash_value = self._hash(virtual_key)

            # Insert into sorted ring
            idx = bisect_right(self.ring, hash_value)
            self.ring.insert(idx, hash_value)
            self.ring_map[hash_value] = node

    def remove_node(self, node: str) -> None:
        """
        Remove a node from the hash ring.

        Removes all virtual node positions for this node.
        """
        if node not in self.nodes:
            return

        self.nodes.discard(node)

        for i in range(self.virtual_nodes):
            virtual_key = f"{node}:{i}"
            hash_value = self._hash(virtual_key)

            # Remove from ring
            if hash_value in self.ring_map:
                self.ring.remove(hash_value)
                del self.ring_map[hash_value]

    def get_node(self, key: str) -> Optional[str]:
        """
        Get the node responsible for a given key.

        Returns the first node clockwise from the key's hash position.

        Args:
            key: The key to look up

        Returns:
            Node name, or None if ring is empty
        """
        if not self.ring:
            return None

        hash_value = self._hash(key)

        # Find first node clockwise from hash position
        idx = bisect_right(self.ring, hash_value)

        # Wrap around if we're past the end
        if idx == len(self.ring):
            idx = 0

        return self.ring_map[self.ring[idx]]

    def get_nodes(self, key: str, count: int = 3) -> list[str]:
        """
        Get multiple nodes for replication.

        Returns 'count' distinct physical nodes clockwise from key.
        Useful for implementing replication.

        Args:
            key: The key to look up
            count: Number of distinct nodes to return

        Returns:
            List of node names (may be fewer than count if not enough nodes)
        """
        if not self.ring:
            return []

        hash_value = self._hash(key)
        idx = bisect_right(self.ring, hash_value)

        result = []
        seen = set()

        for i in range(len(self.ring)):
            pos = (idx + i) % len(self.ring)
            node = self.ring_map[self.ring[pos]]

            if node not in seen:
                seen.add(node)
                result.append(node)

                if len(result) == count:
                    break

        return result


# Example usage and demonstration
if __name__ == "__main__":
    # Create ring with 3 servers
    ch = ConsistentHash(virtual_nodes=150)

    servers = ["cache-server-1", "cache-server-2", "cache-server-3"]
    for server in servers:
        ch.add_node(server)

    # Distribute some keys
    keys = [f"user:{i}" for i in range(1000)]
    distribution = {server: 0 for server in servers}

    for key in keys:
        node = ch.get_node(key)
        distribution[node] += 1

    print("Initial distribution:")
    for server, count in distribution.items():
        print(f"  {server}: {count} keys ({count/10:.1f}%)")

    # Add a new server
    print("\nAdding cache-server-4...")
    ch.add_node("cache-server-4")

    # Recount distribution
    new_distribution = {server: 0 for server in ch.nodes}
    moved = 0

    for key in keys:
        old_node = None
        for server in servers:
            if ch.get_node(key) != server:
                old_node = server
                break

        new_node = ch.get_node(key)
        new_distribution[new_node] += 1

    print("\nNew distribution:")
    for server, count in sorted(new_distribution.items()):
        print(f"  {server}: {count} keys ({count/10:.1f}%)")

    # Demonstrate replication
    print("\nReplication example:")
    key = "important-data"
    replicas = ch.get_nodes(key, count=3)
    print(f"  Key '{key}' replicated to: {replicas}")
