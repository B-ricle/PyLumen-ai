"""Reference solutions for data/problem_bank.json.

They live in the tests folder, never in the app: a test runs each one in the
Docker sandbox and checks it returns exactly the expected values stored in the
bank. So the bank's answer key comes from running code (design decision 3),
and the app never loads a solution.
"""

SOLUTIONS = {
    "greet": "def greet(name):\n    return 'Hello, ' + name + '!'\n",
    "sign": (
        "def sign(n):\n"
        "    if n > 0:\n        return 'positive'\n"
        "    elif n < 0:\n        return 'negative'\n"
        "    return 'zero'\n"
    ),
    "to_fahrenheit": "def to_fahrenheit(celsius):\n    return celsius * 9 / 5 + 32\n",
    "total": (
        "def total(numbers):\n    result = 0\n"
        "    for number in numbers:\n        result += number\n    return result\n"
    ),
    "count_vowels": (
        "def count_vowels(text):\n    count = 0\n"
        "    for letter in text.lower():\n        if letter in 'aeiou':\n            count += 1\n"
        "    return count\n"
    ),
    "largest": (
        "def largest(numbers):\n    biggest = numbers[0]\n"
        "    for number in numbers:\n        if number > biggest:\n            biggest = number\n"
        "    return biggest\n"
    ),
    "only_even": (
        "def only_even(numbers):\n    evens = []\n"
        "    for number in numbers:\n        if number % 2 == 0:\n            evens.append(number)\n"
        "    return evens\n"
    ),
    "is_balanced": (
        "def is_balanced(text):\n    stack = []\n    pairs = {')': '(', ']': '[', '}': '{'}\n"
        "    for char in text:\n"
        "        if char in '([{':\n            stack.append(char)\n"
        "        elif char in pairs:\n"
        "            if not stack or stack.pop() != pairs[char]:\n                return False\n"
        "    return not stack\n"
    ),
    "queue_after": (
        "def queue_after(actions):\n    queue = []\n"
        "    for action in actions:\n"
        "        if action == 'serve':\n"
        "            if queue:\n                queue.pop(0)\n"
        "        else:\n            queue.append(action.split(' ', 1)[1])\n"
        "    return queue\n"
    ),
    "first_repeat": (
        "def first_repeat(items):\n    seen = set()\n"
        "    for item in items:\n        if item in seen:\n            return item\n        seen.add(item)\n"
        "    return None\n"
    ),
    "tree_depth": (
        "def tree_depth(tree):\n    if tree is None:\n        return 0\n"
        "    value, left, right = tree\n"
        "    return 1 + max(tree_depth(left), tree_depth(right))\n"
    ),
    "has_path": (
        "def has_path(graph, start, goal):\n    visited = set()\n    to_visit = [start]\n"
        "    while to_visit:\n        node = to_visit.pop()\n"
        "        if node == goal:\n            return True\n"
        "        if node not in visited:\n            visited.add(node)\n"
        "            to_visit.extend(graph.get(node, []))\n"
        "    return False\n"
    ),
}
