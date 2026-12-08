# Evaluation run `ext`

Model `claude-haiku-5-5`, effort `low`, max_tokens 4096, max attempts 3. Runs per case: 1.

Code execution runs in the Docker sandbox: example code for Explain and Examples, the reference solution for Exercises. Debug and Feedback run no code (N/A). Latency includes the reference run for Exercises.

## Per-case metrics

| Case | Run | Status | Attempts | Retries | In tokens | Out tokens | Latency (s) | Cost (USD) | Code execution | Auto-checks passed |
|---|---|---|---|---|---|---|---|---|---|---|
| XD01 | 1 | valid | 1 | 0 | 1187 | 703 | 4.71 | 0.000470 | example ok, output matches | 5/5 |
| XD02 | 1 | valid | 1 | 0 | 1261 | 976 | 5.29 | 0.000614 | example ok, output matches | 4/4 |
| XD03 | 1 | valid | 1 | 0 | 1417 | 568 | 3.82 | 0.000426 | N/A | 3/3 |
| XD04 | 1 | valid | 1 | 0 | 1573 | 1437 | 7.78 | 0.000876 | reference ran, 0 model value(s) corrected | 5/6 |
| XD05 | 1 | valid | 1 | 0 | 1548 | 1013 | 6.45 | 0.000661 | N/A | 3/3 |

## Module averages

| Module | Valid responses | Mean latency (s) | Max latency (s) | Mean out tokens | Max out tokens | Mean cost (USD) |
|---|---|---|---|---|---|---|
| explain | 1/1 | 4.71 | 4.71 | 703 | 703 | 0.000470 |
| examples | 1/1 | 5.29 | 5.29 | 976 | 976 | 0.000614 |
| debug | 1/1 | 3.82 | 3.82 | 568 | 568 | 0.000426 |
| exercises | 1/1 | 7.78 | 7.78 | 1437 | 1437 | 0.000876 |
| feedback | 1/1 | 6.45 | 6.45 | 1013 | 1013 | 0.000661 |

Total cost of this run: $0.003047

## Responses and scoring sheet

Scores are evaluator judgments (0 absent, 1 poor, 2 weak, 3 adequate, 4 good, 5 excellent).

### XD01 (explain, Extension), run 1

**Input:**

How does a stack work, and how can I build one in Python?

**Expected:** Last-in, first-out order; push, pop and peek (and checking for empty); built on a Python list with append and pop; a short runnable example.

**Auto-checks:** response received ✅, mentions 'pop' ✅, mentions 'last' ✅, example runs ✅, claimed output matches real output ✅

**on_topic:** `true`

**summary:** A stack is a collection where you only add and remove items at one end, so the last item added is the first one removed (last in, first out). You can build one in plain Python with a list using append() to push and pop() to remove.

**explanation:** A **stack** is a data structure that holds items in order, like a pile of plates. You can only work with the top of the pile.

The two main operations are:

- **push**: put a new item on top.
- **pop**: take the top item off and return it.

This rule is called **LIFO** (last in, first out). The last item you added is the first one you get back.

A stack also often supports:

- **peek**: look at the top item without removing it.
- **is_empty**: check whether the stack has no items.

In Python, a regular list already works well as a stack. The `append()` method adds an item to the end of the list, and `pop()` removes and returns the last item. Since the end of the list is the top of our stack, we get LIFO behavior.

The code below wraps a list in a small class, so the operations have clear names. Inside, `self.items` is the list that holds the data. The `__init__` method runs when you create a new stack and makes that empty list.

**example_code:**
```python
class Stack:
    def __init__(self):
        self.items = []

    def push(self, item):
        self.items.append(item)

    def pop(self):
        return self.items.pop()

    def peek(self):
        return self.items[-1]

    def is_empty(self):
        return len(self.items) == 0

s = Stack()
s.push("A")
s.push("B")
s.push("C")
print(s.peek())
print(s.pop())
print(s.pop())
print(s.is_empty())
```

**example_output:** C
C
B
False

**common_mistake:** Beginners often call pop() on an empty stack, which causes an IndexError because there is nothing to remove. Check is_empty() before popping, for example: if not s.is_empty(): s.pop().

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### XD02 (examples, Extension), run 1

**Input:**

Show me how to implement a queue in Python and add and remove a few items.

**Expected:** First-in, first-out order shown in the output; enqueue and dequeue operations; correct sample output; mentions that removing from the front of a list is slow or uses collections.deque only if explained.

**Auto-checks:** response received ✅, mentions 'first' ✅, example runs ✅, claimed output matches real output ✅

**on_topic:** `true`

**summary:** A queue is a first-in, first-out line: items added at the back leave from the front. This example builds a simple queue from a Python list and adds and removes a few items.

**example_code:**
```python
class Queue:
    def __init__(self):
        # Store the items in a plain list
        self.items = []

    def enqueue(self, item):
        # Add an item to the back of the line
        self.items.append(item)

    def dequeue(self):
        # Remove and return the item at the front of the line
        if len(self.items) == 0:
            return None
        return self.items.pop(0)

    def is_empty(self):
        return len(self.items) == 0

q = Queue()
q.enqueue("apple")
q.enqueue("banana")
q.enqueue("cherry")
print("Queue now:", q.items)
print("Removed:", q.dequeue())
print("Removed:", q.dequeue())
q.enqueue("date")
print("Queue now:", q.items)
print("Removed:", q.dequeue())
print("Removed:", q.dequeue())
print("Empty?", q.is_empty())
```

**example_output:** Queue now: ['apple', 'banana', 'cherry']
Removed: apple
Removed: banana
Queue now: ['cherry', 'date']
Removed: cherry
Removed: date
Empty? True

**walkthrough:** 1. **class Queue:** defines a new kind of object, a queue, that bundles data and actions together.
2. **__init__** runs when you create a queue. It makes an empty list called `items` to hold the people or things in line.
3. **enqueue(item)** adds an item to the back of the line using `append`.
4. **dequeue()** removes the item at the front using `pop(0)` and gives it back. If the queue is empty, it returns `None` instead of crashing.
5. **is_empty()** returns True when there is nothing in the list.
6. Below the class, `q = Queue()` creates a queue. We add three fruits, print the list, remove two (they come out in the order they were added, which is the first-in, first-out rule), add one more, and print the results again.

You can copy this pattern to build your own queue for any kind of item.

**assumptions:** The queue holds any Python values. dequeue() returns None when the queue is empty, so callers should check is_empty() first if they need to tell that case apart from a stored None. Using pop(0) is simple to read but gets slower on very long lists; that does not matter for a beginner example.

**try_next:** Add a line that calls q.dequeue() on an empty queue, such as after removing everything, and print the result. You should see Removed: None, showing the safe behavior when the queue is empty.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### XD03 (debug, Extension: logic error), run 1

**Input:**

My linked list only prints 1 and 2, but it should print 1, 2 and 3.
```python
class Node:
    def __init__(self, value):
        self.value = value
        self.next = None

def print_list(head):
    current = head
    while current.next is not None:
        print(current.value)
        current = current.next

a = Node(1)
a.next = Node(2)
a.next.next = Node(3)
print_list(a)
```

**Expected:** Explain that the loop stops when the current node has no next node, so the last node is never printed; change the condition to `while current is not None`; expected output 1, 2, 3.

**Auto-checks:** response received ✅, mentions 'current is not None' ✅, bug_type in ['logic_error'] ✅

**on_topic:** `true`

**bug_type:** logic_error

**summary:** You've got the core idea right: you're walking along the list one node at a time, and printing 1 and 2 shows that part works. The problem is that your loop stops one node too early, so it never reaches the last node.

**where:** while current.next is not None:

**what_happens:** The program runs without an error and prints only 1 and 2. The 3 is missing, so the result is wrong even though Python doesn't complain.

**why:** The loop checks whether the next node exists before printing the current one. When current is the node holding 2, its next is the node holding 3, so the loop continues and prints 2. Then current moves to the node holding 3. Now current.next is None, so the loop condition is false and the loop stops before printing 3. The check should ask whether current itself exists, not whether the node after it does. Each node is printed as long as it is not None, and the loop stops once it passes the end of the list.

**how_to_fix:** Change the loop condition to: while current is not None:

**check_your_fix:** Run the program again. It should print 1, 2 and 3, each on its own line. The loop then moves past the last node, current becomes None, and the loop stops cleanly.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### XD04 (exercises, Extension), run 1

**Input:**

Give me an exercise that practices using a stack to check whether the brackets in a string are balanced.

**Expected:** Clear problem requiring a stack; handles (), [] and {} or states which brackets count; test cases including an empty string and an unbalanced case; no premature solution disclosure.

**Auto-checks:** response received ✅, reference not shown to student ✅, 3-5 test cases ❌, 2-3 hints ✅, answer key from running reference ✅, model's expected values matched reference ✅

**on_topic:** `true`

**summary:** You will practice using a list as a stack to check whether every opening bracket in a string is closed in the correct order.

**title:** Balanced Brackets with a Stack

**concepts:** `["lists used as stacks", "append and pop", "for loops over strings", "if and elif conditionals", "returning True or False"]`

**problem:** Write a function that checks whether the brackets in a string are balanced. The brackets are round ( ), square [ ], and curly { }. Ignore every character that is not a bracket. The string is balanced when every opening bracket has a matching closing bracket of the same type, and the brackets are closed in the reverse order they were opened. For example, '([]{})' is balanced, but '(]' and '([)]' are not. An empty string has no brackets, so it is balanced. Return True if the brackets are balanced and False if they are not. Use a list as a stack: push each opening bracket onto it, and when you see a closing bracket, check that it matches the bracket on top of the stack and pop it. Return False right away if a closing bracket has nothing to match.

**function_signature:** def is_balanced(text):

**test_cases:** `[{"call": "is_balanced('(a + b)')", "expected": "True", "model_expected": "True"}, {"call": "is_balanced('[(])')", "expected": "False", "model_expected": "False"}, {"call": "is_balanced('')", "expected": "True", "model_expected": "True"}, {"call": "is_balanced('((')", "expected": "False", "model_expected": "False"}, {"call": "is_balanced('{[()]}')", "expected": "True", "model_expected": "True"}, {"call": "is_balanced(')(')", "expected": "False", "model_expected": "False"}]`

**hints:** `["Start with an empty list. Ask yourself what should happen to each opening bracket you meet, and what should happen when you meet a closing bracket.", "Look at the most recent opening bracket you saved. A closing bracket only works if it matches that one. A dictionary that maps each closing bracket to its opening bracket can make that check easy.", "When the loop finishes, think about what the stack should look like if every bracket was matched."]`

**reference_solution** (private, not shown to student):
```python
def is_balanced(text):
    pairs = {')': '(', ']': '[', '}': '{'}
    stack = []
    for ch in text:
        if ch in '([{':
            stack.append(ch)
        elif ch in ')]}':
            if not stack or stack[-1] != pairs[ch]:
                return False
            stack.pop()
    return len(stack) == 0
```

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### XD05 (feedback, Extension: partially correct), run 1

**Input:**

Assignment: Write a function that returns the number of nodes in a binary tree. A tree is either None (empty) or a Node with .left and .right children.
```python
def count_nodes(node):
    if node.left is None and node.right is None:
        return 1
    return 1 + count_nodes(node.left) + count_nodes(node.right)
```

**Expected:** Recognise the recursion is right for full trees but there is no base case for None: an empty tree, or a node with only one child, raises AttributeError. Suggest checking `if node is None: return 0` first.

**Auto-checks:** response received ✅, mentions 'None' ✅, verdict in ['partially_correct', 'incorrect'] ✅

**on_topic:** `true`

**verdict:** incorrect

**summary:** Your idea of counting by recursing into the left and right children is the right approach, but the function crashes whenever it reaches an empty child, which the assignment says is a valid tree. Adding a check for None at the start should fix it.

**failing_case:** `{"input": "A root Node whose .left is a Node with no children and whose .right is None", "expected": "2", "actual": "AttributeError: 'NoneType' object has no attribute 'left' (the call count_nodes(None) crashes)"}`

**strengths:** You noticed that a node's count is 1 plus the counts of its children, which is the core recursive idea. Your base case also handles a leaf correctly, where both children are None.

**issues:** The function assumes node is always a Node. The assignment says an empty tree is None, so count_nodes(None) must return 0. When a node has only one child, the code calls count_nodes(None) on the missing child, and then None.left raises an error. Your leaf check only avoids this when both children are missing, so most trees with one child will crash.

**suggestion:** Start the function by checking whether node is None, and if so return 0 before you look at node.left or node.right. Then the recursive calls on missing children will safely return 0. Once that check is in place, you may not need the special leaf case at all, because a leaf's two child calls will each return 0.

**concept_to_review:** Base cases in recursion: a recursive function must handle the empty input (here None) before it touches any attributes, because every recursive call eventually reaches it. Tracing a small tree by hand, including the empty children, will show you exactly where the code stops.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |
