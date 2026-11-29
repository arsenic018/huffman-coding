import heapq
import itertools
import sys


class Node:
    _counter = itertools.count()  # gives each node a creation order for tie-breaking

    def __init__(self, char, freq, left=None, right=None):
        self.char = char
        self.freq = freq
        self.left = left
        self.right = right
        self.order = next(Node._counter)

    def is_leaf(self):
        return self.left is None and self.right is None

    def __lt__(self, other):
        # lower freq comes first; on a tie, the node created earlier comes first
        if self.freq != other.freq:
            return self.freq < other.freq
        else:
            return self.order < other.order


def parse_args(argv):
    # usage: python3 huffman.py <filename> <-s | -i>
    #   -s = case-sensitive, -i = case-insensitive
    if len(argv) != 3:
        print("Usage: python3 huffman.py <filename> <-s | -i>")
        print("  -s  case-sensitive   ('A' and 'a' are different)")
        print("  -i  case-insensitive ('A' and 'a' are the same)")
        sys.exit(1)

    filename = argv[1]
    flag = argv[2].lower()

    if flag in ("-s", "s", "sensitive"):
        case_sensitive = True
    elif flag in ("-i", "i", "insensitive"):
        case_sensitive = False
    else:
        print("Error: second argument must be -s or -i")
        sys.exit(1)

    return filename, case_sensitive


def read_input(filename, case_sensitive):
    # reads the whole file; lowercases it if case-insensitive
    try:
        with open(filename, "rb") as f:
            raw = f.read()
    except OSError:
        print("Error: could not open file '" + filename + "'")
        sys.exit(1)

    # Windows PowerShell saves files as UTF-16 by default; detect it by its
    # byte-order mark so we don't read the BOM and null bytes as characters
    if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
        text = raw.decode("utf-16")
    else:
        text = raw.decode("utf-8-sig", errors="replace")

    # treat Windows line endings (\r\n) as a single newline
    text = text.replace("\r\n", "\n")

    if not case_sensitive:
        text = text.lower()
    return text


def count_frequencies(text):
    # returns a dict mapping each character to the number of times it appears
    freq = {}
    for c in text:
        if c in freq:
            freq[c] = freq[c] + 1
        else:
            freq[c] = 1
    return freq


def build_priority_queue(freq):
    # makes one leaf Node per character and returns them as a min-heap ordered by frequency
    heap = []
    for c in sorted(freq):
        heap.append(Node(c, freq[c]))
    heapq.heapify(heap)
    return heap


def show_char(c):
    # makes whitespace characters visible when printing
    if c == " ":
        return "' '"
    if c == "\n":
        return "'\\n'"
    if c == "\t":
        return "'\\t'"
    if c == "\r":
        return "'\\r'"
    if not c.isprintable():
        return "'\\x" + format(ord(c), "02x") + "'"
    return "'" + c + "'"


def tree_to_string(node):
    # one-line form of a subtree: leaf = 'a':3, internal = (freq: left right)
    if node.is_leaf():
        return show_char(node.char) + ":" + str(node.freq)
    return ("(" + str(node.freq) + ": "
            + tree_to_string(node.left) + " "
            + tree_to_string(node.right) + ")")


def print_forest(heap, iteration):
    # prints every subtree currently in the priority queue, smallest first
    print("Iteration " + str(iteration) + ": " + str(len(heap)) + " subtree(s)")
    for node in sorted(heap):
        print("  " + tree_to_string(node))
    print()


def build_huffman_tree(heap):
    # merges the two smallest subtrees until only one tree is left
    if len(heap) == 0:
        return None

    iteration = 1
    while len(heap) > 1:
        x = heapq.heappop(heap)
        y = heapq.heappop(heap)
        z = Node(None, x.freq + y.freq, x, y)
        heapq.heappush(heap, z)
        print_forest(heap, iteration)
        iteration = iteration + 1

    return heapq.heappop(heap)


def generate_codes(root):
    # walks the tree: left edge = '0', right edge = '1'
    codes = {}
    if root is None:
        return codes
    if root.is_leaf():  # only one distinct character in the file
        codes[root.char] = "0"
        return codes

    stack = [(root, "")]
    while len(stack) > 0:
        node, code = stack.pop()
        if node.is_leaf():
            codes[node.char] = code
        else:
            stack.append((node.right, code + "1"))
            stack.append((node.left, code + "0"))
    return codes


def encode_text(text, codes):
    # builds a list of codes and joins once (much faster than += on large files)
    parts = []
    for c in text:
        parts.append(codes[c])
    return "".join(parts)


def print_tree(node, prefix="", edge=""):
    # prints the full prefix tree sideways, one node per line
    if node is None:
        return
    if node.is_leaf():
        print(prefix + edge + show_char(node.char) + " (" + str(node.freq) + ")")
    else:
        print(prefix + edge + "[" + str(node.freq) + "]")
        print_tree(node.left, prefix + "    ", "0-- ")
        print_tree(node.right, prefix + "    ", "1-- ")


def print_code_table(freq, codes):
    print("Character  Frequency  Code")
    for c in sorted(codes, key=lambda ch: (len(codes[ch]), ch)):
        print(show_char(c).ljust(11) + str(freq[c]).ljust(11) + codes[c])


def main():
    filename, case_sensitive = parse_args(sys.argv)
    text = read_input(filename, case_sensitive)

    if len(text) == 0:
        print("Input file is empty. Nothing to encode.")
        return

    freq = count_frequencies(text)
    heap = build_priority_queue(freq)

    print("Initial priority queue: " + str(len(heap)) + " subtree(s)")
    for node in sorted(heap):
        print("  " + tree_to_string(node))
    print()

    root = build_huffman_tree(heap)
    codes = generate_codes(root)
    encoded = encode_text(text, codes)

    print("===== Complete Prefix Tree =====")
    print_tree(root)
    print()

    print("===== Code Table =====")
    print_code_table(freq, codes)
    print()

    print("===== Encoded Input =====")
    print(encoded)
    print()
    print("Original size: " + str(len(text) * 8) + " bits")
    print("Encoded size:  " + str(len(encoded)) + " bits")


if __name__ == "__main__":
    main()