# Evaluation run `final`

Model `claude-haiku-5-5`, effort `low`, max_tokens 4096, max attempts 3. Runs per case: 1.

Code execution runs in the Docker sandbox: example code for Explain and Examples, the reference solution for Exercises. Debug and Feedback run no code (N/A). Latency includes the reference run for Exercises.

## Per-case metrics

| Case | Run | Status | Attempts | Retries | In tokens | Out tokens | Latency (s) | Cost (USD) | Code execution | Auto-checks passed |
|---|---|---|---|---|---|---|---|---|---|---|
| EX01 | 1 | valid | 1 | 0 | 1189 | 590 | 4.75 | 0.000414 | example ok, output matches | 4/4 |
| EX02 | 1 | valid | 1 | 0 | 1193 | 749 | 4.97 | 0.000494 | example ok, output matches | 5/5 |
| EX03 | 1 | valid | 1 | 0 | 1191 | 723 | 4.86 | 0.000481 | example ok, output matches | 6/6 |
| EG01 | 1 | valid | 1 | 0 | 1266 | 654 | 4.92 | 0.000454 | example ok, output matches | 4/4 |
| EG02 | 1 | valid | 1 | 0 | 1264 | 767 | 4.64 | 0.000510 | example ok, output matches | 4/4 |
| EG03 | 1 | valid | 1 | 0 | 1264 | 800 | 4.59 | 0.000526 | example ok, output matches | 4/4 |
| DB01 | 1 | valid | 1 | 0 | 1314 | 334 | 3.68 | 0.000298 | N/A | 3/3 |
| DB02 | 1 | valid | 1 | 0 | 1331 | 343 | 2.93 | 0.000305 | N/A | 3/3 |
| DB03 | 1 | valid | 1 | 0 | 1347 | 401 | 3.30 | 0.000335 | N/A | 3/3 |
| ES01 | 1 | valid | 1 | 0 | 1567 | 606 | 4.12 | 0.000460 | reference ran, 0 model value(s) corrected | 6/6 |
| ES02 | 1 | valid | 1 | 0 | 1565 | 630 | 3.21 | 0.000472 | reference ran, 0 model value(s) corrected | 6/6 |
| ES03 | 1 | valid | 1 | 0 | 1576 | 875 | 5.07 | 0.000595 | reference ran, 1 model value(s) corrected | 5/6 |
| FB01 | 1 | valid | 1 | 0 | 1482 | 378 | 3.45 | 0.000337 | N/A | 3/3 |
| FB02 | 1 | valid | 1 | 0 | 1515 | 587 | 4.71 | 0.000445 | N/A | 3/3 |
| FB03 | 1 | valid | 1 | 0 | 1497 | 478 | 3.70 | 0.000389 | N/A | 3/3 |

## Module averages

| Module | Valid responses | Mean latency (s) | Max latency (s) | Mean out tokens | Max out tokens | Mean cost (USD) |
|---|---|---|---|---|---|---|
| explain | 3/3 | 4.86 | 4.97 | 687 | 749 | 0.000463 |
| examples | 3/3 | 4.72 | 4.92 | 740 | 800 | 0.000497 |
| debug | 3/3 | 3.30 | 3.68 | 359 | 401 | 0.000313 |
| exercises | 3/3 | 4.13 | 5.07 | 704 | 875 | 0.000509 |
| feedback | 3/3 | 3.95 | 4.71 | 481 | 587 | 0.000390 |

Total cost of this run: $0.006514

## Responses and scoring sheet

Scores are evaluator judgments (0 absent, 1 poor, 2 weak, 3 adequate, 4 good, 5 excellent).

### EX01 (explain, Easy), run 1

**Input:**

What is a variable in Python, and how is it different from a constant?

**Expected:** Explain variables and the convention for constants in Python (not enforced by the language).

**Auto-checks:** response received ✅, mentions 'constant' ✅, example runs ✅, claimed output matches real output ✅

**on_topic:** `true`

**summary:** A variable is a name that points to a value you can change later, while Python has no true constant; by convention, a name written in ALL_CAPS is meant to stay the same.

**explanation:** A **variable** is a name you attach to a value so you can use that value later. You create one with the equals sign: `score = 10` means "the name score now refers to the value 10." Note that `=` means *assign*, not *equals* as in math.

You can reassign a variable at any time: `score = 25` replaces the old value. The name stays the same; only the value it points to changes.

A **constant** is a value that should never change, like the number of days in a week. Python does not have a special rule that blocks changing a constant. Instead, programmers follow a convention: they write the name in ALL_CAPS, such as `MAX_SCORE = 100`. This is a signal to other people (and to yourself) that the value should stay fixed. Python will still let you change it, so the discipline comes from the programmer.

So the difference is mostly about intent: variables are expected to change, and names written in ALL_CAPS are expected to stay the same.

**example_code:**
```python
score = 10
print(score)
score = 25
print(score)
MAX_SCORE = 100
print(MAX_SCORE)
```

**example_output:** 10
25
100

**common_mistake:** Beginners often think a name in ALL_CAPS is protected, so Python will raise an error if it is changed. It won't. For example, `MAX_SCORE = 100` followed by `MAX_SCORE = 200` runs without complaint. To avoid bugs, simply don't reassign names written in ALL_CAPS; the capital letters are a promise you make to yourself, not a rule Python enforces.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### EX02 (explain, Easy), run 1

**Input:**

Explain the difference between a for loop and a while loop. When should I use each?

**Expected:** Accurate distinction, appropriate use cases, beginner-friendly examples.

**Auto-checks:** response received ✅, mentions 'for' ✅, mentions 'while' ✅, example runs ✅, claimed output matches real output ✅

**on_topic:** `true`

**summary:** A for loop repeats code a known number of times or once for each item in a collection, while a while loop repeats code as long as a condition stays true, so it is useful when you do not know in advance how many repeats you need.

**explanation:** A **loop** is a way to run the same code more than once.

**for loop**: Use it when you know what you are going through. Python takes one item at a time from a list (or a range of numbers) and runs the body of the loop once for each item.

- `for item in my_list:` means "for each item in my_list, do this."
- `range(3)` gives the numbers 0, 1, 2. It stops before 3.

**while loop**: Use it when you want to keep going until something changes. Python checks a **condition** (a question that is either True or False) before each run. If it is True, the body runs. If it is False, the loop stops.

- `while condition:` means "as long as this is True, keep doing this."
- You must change something inside the loop, or the condition may never become False. That is called an **infinite loop**, and the program will keep running forever.

**When to choose which:**

1. Do you have a list, or a known count? Use a **for** loop.
2. Are you waiting for something to happen, such as a number reaching a goal? Use a **while** loop.

A good rule: if you can finish the sentence "for each ...", choose for. If you need "keep going until ...", choose while.

**example_code:**
```python
total = 0
for n in [1, 2, 3]:
    total = total + n
print("for loop total:", total)

count = 1
while count < 4:
    print("while count:", count)
    count = count + 1
```

**example_output:** for loop total: 6
while count: 1
while count: 2
while count: 3

**common_mistake:** Forgetting to change the variable used in the while condition. For example, `count = 1` followed by `while count < 4:` with no `count = count + 1` inside the loop means `count` never grows, so the condition is always True and the program runs forever. Always make sure something inside a while loop moves it toward the point where the condition becomes False. Stop a runaway program with Ctrl+C.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### EX03 (explain, Medium), run 1

**Input:**

Explain how functions, parameters, arguments, and return values work together.

**Expected:** Distinguish each concept and demonstrate their relationship.

**Auto-checks:** response received ✅, mentions 'parameter' ✅, mentions 'argument' ✅, mentions 'return' ✅, example runs ✅, claimed output matches real output ✅

**on_topic:** `true`

**summary:** A function is a named block of code you can call again and again. Parameters are the names it uses for inputs, arguments are the actual values you pass in when you call it, and return sends a result back to the caller.

**explanation:** Think of a function as a recipe. The recipe has a name and a list of ingredients it needs.

1. **Define a function** with the `def` keyword, a name, and parentheses. Everything indented under it is the function's body.
2. **Parameters** are the variable names listed inside the parentheses, such as `name`. They are placeholders that receive values when the function runs.
3. **Arguments** are the real values you put between the parentheses when you call the function, such as `"Ada"`. Python copies each argument into the matching parameter.
4. **Return values**: the `return` keyword sends a result back to whoever called the function. Without `return`, a function gives back `None`, which means "nothing". Code after `return` does not run.
5. **Putting it together**: the call `add(2, 3)` passes the arguments 2 and 3, which fill the parameters `a` and `b`. The function computes `a + b` and returns 5, and that 5 can be stored in a variable or printed.

Note: `print()` shows a value on the screen, but it does not send it back. Use `return` when you want to use the result later in your code.

**example_code:**
```python
def add(a, b):
    total = a + b
    return total

def greet(name):
    print("Hello,", name)

result = add(2, 3)
print("Sum:", result)
greet("Ada")
print(add(10, 5) * 2)
```

**example_output:** Sum: 5
Hello, Ada
30

**common_mistake:** Beginners often call a function that uses `return` and expect to see the answer on screen, but nothing appears, or they write `print(add(2, 3))` and then try to use the printed text as a number. Remember that `return` gives a value back to your code, and `print` only displays it. If you need to use the result later, save it in a variable like `result = add(2, 3)`, and use `print(result)` only when you want to show it.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### EG01 (examples, Easy), run 1

**Input:**

Show me an example of using an if-elif-else statement to determine a student's letter grade.

**Expected:** Executable code, consistent grade boundaries, explanation and sample output.

**Auto-checks:** response received ✅, mentions 'elif' ✅, example runs ✅, claimed output matches real output ✅

**on_topic:** `true`

**summary:** This example uses if, elif, and else to turn a numeric score into a letter grade. Each condition is checked in order, and the first one that is true decides the grade.

**example_code:**
```python
score = 84

# Check each range from highest to lowest; the first true condition wins
if score >= 90:
    grade = "A"
elif score >= 80:
    grade = "B"
elif score >= 70:
    grade = "C"
elif score >= 60:
    grade = "D"
else:
    grade = "F"

print("Score:", score)
print("Letter grade:", grade)
```

**example_output:** Score: 84
Letter grade: B

**walkthrough:** 1. `score = 84` stores the student's score in a variable named `score`.
2. `if score >= 90:` checks whether the score is 90 or higher. 84 is not, so Python skips this block.
3. `elif score >= 80:` checks the next range. 84 is at least 80, so this condition is true. Python sets `grade` to "B".
4. Once one branch runs, Python skips the remaining `elif` and `else` parts. That is why a score of 84 never reaches the "C", "D", or "F" checks.
5. The two `print` lines show the score and the grade.

To write your own version, list your ranges from highest to lowest, put each one in an `elif`, and use `else` for everything left over.

**assumptions:** The score is a number (an integer or decimal) between 0 and 100. Scores outside that range are not handled: a score above 100 would still get an "A", and a negative score would get an "F". Ranges are checked from highest to lowest, so the order matters.

**try_next:** Change `score = 84` to `score = 95`. The output should change to "Letter grade: A" because the first condition, `score >= 90`, is now true.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### EG02 (examples, Medium), run 1

**Input:**

Demonstrate how to iterate through a list and calculate the average of its elements.

**Expected:** Correct iteration, sum and division for a nonempty list; explanation and output.

**Auto-checks:** response received ✅, mentions 'for' ✅, example runs ✅, claimed output matches real output ✅

**on_topic:** `true`

**summary:** This example loops through a list of numbers, adds them up, and divides by how many there are to get the average.

**example_code:**
```python
scores = [70, 85, 90, 65, 80]
# Start the total at zero
total = 0
# Visit each score in the list and add it to the total
for score in scores:
    total = total + score
# Count how many scores there are
count = len(scores)
# Average is the total divided by the count
average = total / count
print("Scores:", scores)
print("Total:", total)
print("Count:", count)
print("Average:", average)
```

**example_output:** Scores: [70, 85, 90, 65, 80]
Total: 390
Count: 5
Average: 78.0

**walkthrough:** 1. `scores = [70, 85, 90, 65, 80]` creates a list holding five numbers. The list is stored in the variable `scores`.
2. `total = 0` creates a variable that will hold the running sum. It starts at zero.
3. `for score in scores:` is a loop. Python takes each item from the list one at a time and stores it in `score`. The indented line runs once for each item.
4. `total = total + score` adds the current item to `total`. After the loop finishes, `total` holds the sum of all items (70 + 85 + 90 + 65 + 80 = 390).
5. `count = len(scores)` uses the built-in `len()` function to count the items in the list, which is 5.
6. `average = total / count` divides the sum by the count. The `/` operator always gives a decimal result, so 390 / 5 becomes 78.0.
7. The four `print` lines show the list and each result.

To write your own version: create a list, set a total to 0, loop with `for`, add each item to the total, then divide by the number of items.

**assumptions:** The list must contain at least one number. An empty list would make `count` equal 0, and dividing by zero would cause an error. The list must also contain only numbers, since `+` cannot add text to a number in this way.

**try_next:** Add an empty list check by changing the code to `scores = []`, which will cause a ZeroDivisionError. Or add a new score such as 100 to the list and expect the average to change to 82.0.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### EG03 (examples, Medium), run 1

**Input:**

Show me how to use a dictionary to count the frequency of words in a sentence.

**Expected:** Correct word counting, executable code and sample output; explain tokenization assumptions.

**Auto-checks:** response received ✅, mentions 'split' ✅, example runs ✅, claimed output matches real output ✅

**on_topic:** `true`

**summary:** This example uses a dictionary to count how many times each word appears in a sentence. Each word becomes a key, and its count is the value.

**example_code:**
```python
sentence = "the cat sat on the mat and the cat ran"
# Split the sentence into a list of words
words = sentence.split()
# Start with an empty dictionary to hold the counts
counts = {}
# Look at each word one at a time
for word in words:
    # If we have seen this word before, add one to its count
    if word in counts:
        counts[word] = counts[word] + 1
    # Otherwise, this is the first time, so start its count at 1
    else:
        counts[word] = 1
# Print each word and how many times it appeared
for word in counts:
    print(word, counts[word])
```

**example_output:** the 3
cat 2
sat 1
on 1
mat 1
and 1
ran 1

**walkthrough:** 1. `sentence` holds the text we want to analyze.
2. `sentence.split()` breaks the text at each space and gives a list of words: `['the', 'cat', 'sat', ...]`.
3. `counts = {}` creates an empty dictionary. A dictionary stores pairs of a key (the word) and a value (the count).
4. The first `for` loop visits each word in the list.
5. The `if word in counts:` check asks whether the word is already a key. If it is, we read its current count with `counts[word]`, add 1, and save it back.
6. If the word is not yet in the dictionary, the `else` branch creates it with a count of 1.
7. The last loop goes through the dictionary and prints each word with its count. Dictionaries remember insertion order in modern Python, so words print in the order they first appeared.

**assumptions:** The code assumes the words are separated by single spaces and that capitalization and punctuation do not matter. For example, 'The' and 'the' would be counted separately, and 'cat.' would differ from 'cat'. The sample sentence has none of these issues, so it works as written.

**try_next:** Change the sentence to "The cat and the dog" and run it. You should see 'the 2' printed first, followed by 'cat 1', 'and 1', and 'dog 1'. Then try lowercasing the sentence with sentence.lower() before splitting to see how it merges 'The' and 'the'.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### DB01 (debug, Syntax error), run 1

**Input:**

Why doesn't my code work?
```python
age = 18
if age >= 18
    print("Adult")
```

**Expected:** Identify missing colon, explain syntax error and guide correction.

**Auto-checks:** response received ✅, mentions 'colon' ✅, bug_type in ['syntax_error'] ✅

**on_topic:** `true`

**bug_type:** syntax_error

**summary:** You're close: your if-statement and the comparison age >= 18 are set up correctly, and the indented print is in the right place. The problem is that the if line is missing a colon at the end.

**where:** if age >= 18

**what_happens:** Python refuses to run the program at all and shows a SyntaxError, pointing at the end of the if line, with a message similar to "expected ':'". A syntax error means Python could not read the code's grammar, so nothing was printed.

**why:** In Python, every line that starts a block, such as if, else, for, or while, must end with a colon (:). The colon tells Python that the indented lines underneath belong to that if. Without it, Python does not know where the condition ends or that a block is coming.

**how_to_fix:** if age >= 18:

**check_your_fix:** After adding the colon and running the program, it should print: Adult. Since age is 18, the condition age >= 18 is true, so the indented print runs.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### DB02 (debug, Runtime error), run 1

**Input:**

My program crashes when I run it. Can you help?
```python
numbers = [10, 20, 30]
for i in range(4):
    print(numbers[i])
```

**Expected:** Identify IndexError at index 3, explain valid indices and guide correction.

**Auto-checks:** response received ✅, mentions 'IndexError' ✅, bug_type in ['runtime_error'] ✅

**on_topic:** `true`

**bug_type:** runtime_error

**summary:** You've set up the list and loop in a clear way, which is a great start; the problem is that the loop runs one time too many for a list of three items.

**where:** for i in range(4):

**what_happens:** The program prints 10, 20, 30, and then stops with an IndexError: list index out of range. An IndexError means you asked for a position in the list that does not exist. Positions start at 0, so the list has positions 0, 1 and 2, but the loop also tries position 3.

**why:** range(4) produces the numbers 0, 1, 2 and 3, so i takes the value 3 on the last pass. numbers[3] looks for a fourth item, and there are only three, so Python stops the program.

**how_to_fix:** for i in range(len(numbers)):

**check_your_fix:** Once fixed, the program should print 10, 20 and 30, each on its own line, and then finish without any error. Using len(numbers) means the loop will still work if you add or remove items from the list later.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### DB03 (debug, Logical error), run 1

**Input:**

My function isn't calculating the factorial correctly.
```python
def factorial(n):
    result = 0
    for i in range(1, n + 1):
        result *= i
    return result
print(factorial(5))
```

**Expected:** Explain why initializing result to 0 causes failure; initialize to 1; expected output 120.

**Auto-checks:** response received ✅, mentions '120' ✅, bug_type in ['logic_error'] ✅

**on_topic:** `true`

**bug_type:** logic_error

**summary:** You've set up the loop over the numbers 1 through n correctly, which is the heart of a factorial, and the problem is just one starting value: result begins at 0, so it can never grow above 0.

**where:** result = 0

**what_happens:** The program runs without any error message and prints 0 instead of 120. Python does not complain, because the code is valid. It just produces the wrong answer, which is what we call a logic error.

**why:** Multiplying anything by 0 gives 0. The loop does result *= i, which means result = result * i, so on the first pass result is 0 * 1, which is 0. Every pass after that multiplies 0 by another number, so it stays 0 all the way to the end. A factorial needs to start from 1, because 1 is the value that leaves the first multiplication unchanged. Adding (+) would need 0 as its start, but multiplying (*) needs 1.

**how_to_fix:** result = 1

**check_your_fix:** After changing that one line, print(factorial(5)) should print 120, because 1 x 1 x 2 x 3 x 4 x 5 = 120. Try factorial(1) too; it should print 1.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### ES01 (exercises, Easy), run 1

**Input:**

Generate a beginner Python exercise that helps me practice conditional statements.

**Expected:** Clear problem, appropriate difficulty, examples and test cases; no premature solution disclosure.

**Auto-checks:** response received ✅, reference not shown to student ✅, 3-5 test cases ✅, 2-3 hints ✅, answer key from running reference ✅, model's expected values matched reference ✅

**on_topic:** `true`

**summary:** You will practice using if, elif, and else statements to choose a result based on a number's range.

**title:** Grade Letter Checker

**concepts:** `["if statements", "elif statements", "else statements", "comparison operators", "return values"]`

**problem:** Write a function that takes a numeric score and returns a letter grade as a string.

Rules:
- 90 or above returns `'A'`
- 80 to 89 (including 80 and 89) returns `'B'`
- 70 to 79 returns `'C'`
- 60 to 69 returns `'D'`
- Below 60 returns `'F'`

The function should **return** the letter, not print it. If the score is negative or greater than 100, return `'Invalid'`.

**function_signature:** def grade_letter(score):

**test_cases:** `[{"call": "grade_letter(95)", "expected": "'A'", "model_expected": "'A'"}, {"call": "grade_letter(85)", "expected": "'B'", "model_expected": "'B'"}, {"call": "grade_letter(70)", "expected": "'C'", "model_expected": "'C'"}, {"call": "grade_letter(45)", "expected": "'F'", "model_expected": "'F'"}, {"call": "grade_letter(101)", "expected": "'Invalid'", "model_expected": "'Invalid'"}]`

**hints:** `["Start by checking the highest range first, then work your way down with elif.", "Remember that the else branch handles everything left over after the earlier checks.", "Check for invalid scores (below 0 or above 100) before checking the letter ranges."]`

**reference_solution** (private, not shown to student):
```python
def grade_letter(score):
    if score < 0 or score > 100:
        return 'Invalid'
    elif score >= 90:
        return 'A'
    elif score >= 80:
        return 'B'
    elif score >= 70:
        return 'C'
    elif score >= 60:
        return 'D'
    else:
        return 'F'
```

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### ES02 (exercises, Medium), run 1

**Input:**

Generate a Python exercise that requires me to use loops and lists together.

**Expected:** Clear problem requiring both concepts, examples and test cases; no premature solution disclosure.

**Auto-checks:** response received ✅, reference not shown to student ✅, 3-5 test cases ✅, 2-3 hints ✅, answer key from running reference ✅, model's expected values matched reference ✅

**on_topic:** `true`

**summary:** You will practice using loops and lists together by building a function that scans a list and collects matching values.

**title:** Collect the Evens

**concepts:** `["lists", "for loops", "if statements", "building a new list", "returning values"]`

**problem:** Write a function called `only_evens` that takes one parameter, `numbers`, which is a list of whole numbers. It should return a **new list** containing only the even numbers from `numbers`, in the same order they appeared.

Rules:
- An even number is one that divides by 2 with no remainder (for example, 4 and 0 are even; 7 is not).
- If `numbers` is empty, return an empty list `[]`.
- If no numbers are even, return an empty list `[]`.
- Do not change the original list.

**function_signature:** def only_evens(numbers):

**test_cases:** `[{"call": "only_evens([1, 2, 3, 4, 5, 6])", "expected": "[2, 4, 6]", "model_expected": "[2, 4, 6]"}, {"call": "only_evens([7, 9, 11])", "expected": "[]", "model_expected": "[]"}, {"call": "only_evens([])", "expected": "[]", "model_expected": "[]"}, {"call": "only_evens([0, -2, 5, 8])", "expected": "[0, -2, 8]", "model_expected": "[0, -2, 8]"}, {"call": "only_evens([10])", "expected": "[10]", "model_expected": "[10]"}]`

**hints:** `["Start by creating an empty list before your loop, then think about what you need to add to it as you go.", "Use a for loop to visit each item in `numbers`. Inside the loop, ask whether the current item leaves no remainder when divided by 2.", "Inside an if statement, use `append` to add the current item to your new list, and return that list after the loop finishes."]`

**reference_solution** (private, not shown to student):
```python
def only_evens(numbers):
    result = []
    for n in numbers:
        if n % 2 == 0:
            result.append(n)
    return result
```

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### ES03 (exercises, Hard (introductory level)), run 1

**Input:**

Generate a challenging introductory Python exercise involving functions, dictionaries, and string manipulation.

**Expected:** Clear problem requiring all three concepts, examples and test cases; no premature solution disclosure.

**Auto-checks:** response received ✅, reference not shown to student ✅, 3-5 test cases ✅, 2-3 hints ✅, answer key from running reference ✅, model's expected values matched reference ❌

**on_topic:** `true`

**summary:** You will practice writing a function that uses a dictionary and string manipulation together to count word occurrences in a sentence.

**title:** Word Frequency Counter

**concepts:** `["functions", "dictionaries", "string manipulation", "loops", "lowercasing and splitting strings"]`

**problem:** Write a function called `word_counts` that takes one string `text` and returns a dictionary. The keys should be the words in the text, and the values should be how many times each word appears.

Rules:
- Ignore letter case, so `The` and `the` count as the same word. Store all keys in lowercase.
- Treat any punctuation at the start or end of a word as not part of the word. For example, `hello,` counts as `hello`. Only letters and digits are kept as part of a word, and you can remove other characters from each word's start and end.
- Words are separated by spaces.
- If the text is an empty string, return an empty dictionary `{}`.
- Words that become empty after removing punctuation should be skipped.

Split the work into small steps: lowercase the text, split it into words, clean each word, then count with a dictionary.

**function_signature:** def word_counts(text):

**test_cases:** `[{"call": "word_counts('the cat and the hat')", "expected": "{'the': 2, 'cat': 1, 'and': 1, 'hat': 1}", "model_expected": "{'the': 2, 'cat': 1, 'and': 1, 'hat': 1}"}, {"call": "word_counts('Hello, hello!')", "expected": "{'hello': 2}", "model_expected": "{'hello': 2}"}, {"call": "word_counts('')", "expected": "{}", "model_expected": "{}"}, {"call": "word_counts('Yes . . . no!')", "expected": "{'yes': 1, 'no': 1}", "model_expected": "{'yes': 1, 'no': 1}"}, {"call": "word_counts('Don\\'t stop')", "expected": "{\"don't\": 1, 'stop': 1}", "model_expected": "{'don\\'t': 1, 'stop': 1}"}]`

**hints:** `["Start by changing the whole text to lowercase, then use the string method that splits text into a list of words at spaces.", "Think about a dictionary that starts empty. For each word, ask whether it is already a key before deciding how to update its count.", "For cleaning, a string can be stripped of characters you choose from its start and end. Check each word after cleaning, and skip it if nothing is left."]`

**reference_solution** (private, not shown to student):
```python
def word_counts(text):
    counts = {}
    words = text.lower().split()
    for word in words:
        cleaned = word.strip('.,!?;:"()')
        if cleaned == '':
            continue
        if cleaned in counts:
            counts[cleaned] += 1
        else:
            counts[cleaned] = 1
    return counts
```

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### FB01 (feedback, Correct submission), run 1

**Input:**

Assignment: Write a function that determines whether an integer is even.
```python
def is_even(n):
    return n % 2 == 0
```

**Expected:** Recognize correct implementation, explain modulo and provide constructive reinforcement.

**Auto-checks:** response received ✅, mentions '%' ✅, verdict in ['correct'] ✅

**on_topic:** `true`

**verdict:** correct

**summary:** Your function correctly decides whether an integer is even, and it works for every integer input, including negative numbers and zero. Nice work.

**failing_case:** `{"input": "none", "expected": "none", "actual": "none"}`

**strengths:** You used the modulo operator (%) to find the remainder after dividing by 2, and compared it to 0. This is a clear and standard way to test for evenness, and your function returns True or False directly.

**issues:** Nothing is wrong. For example, is_even(4) returns True, is_even(7) returns False, is_even(0) returns True, and is_even(-6) returns True, which all match the assignment.

**suggestion:** No change is needed. As an optional habit, you could add a short docstring above the function explaining what it returns, which helps others (and future you) read it quickly.

**concept_to_review:** Modulo (%) and comparison with ==: the remainder operator tells you what is left over after division, and comparing it to 0 turns that into a True or False answer. Learning this pattern will help you with many problems that ask you to check divisibility or alternate between cases.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### FB02 (feedback, Partially correct submission), run 1

**Input:**

Assignment: Write a function that returns the largest number in a nonempty list of integers.
```python
def find_max(numbers):
    largest = 0
    for number in numbers:
        if number > largest:
            largest = number
    return largest
```

**Expected:** Identify failure for all-negative lists. Test [-8, -3, -12]: expected -3, actual 0. Explain initialization issue.

**Auto-checks:** response received ✅, mentions 'negative' ✅, verdict in ['partially_correct'] ✅

**on_topic:** `true`

**verdict:** partially_correct

**summary:** Your loop logic for finding the biggest value is sound, and it works whenever the list has a positive number in it. It breaks on lists where every number is negative, because the starting value of 0 is never replaced.

**failing_case:** `{"input": "[-5, -2, -9]", "expected": "-2", "actual": "0"}`

**strengths:** You used a clear loop that compares each number to a running largest value and updates it when a bigger one appears. That is the core idea behind finding a maximum, and your variable names make the intent easy to follow.

**issues:** You start largest at 0, which assumes the answer is at least 0. The assignment allows any nonempty list of integers, including all-negative lists. In those lists, no number is greater than 0, so largest stays 0 and the function returns a number that is not in the list.

**suggestion:** Instead of starting with a fixed number, start largest with a value that comes from the list itself, such as the first element, numbers[0]. Then the loop only needs to compare the remaining numbers against it. This also guarantees the starting value is one of the real inputs.

**concept_to_review:** Initializing a running value (sometimes called an accumulator). The starting value must be something that is guaranteed to be valid for every possible input, not just the typical ones. Thinking about edge cases like all-negative or single-element lists will help you spot this kind of bug in future code.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |

### FB03 (feedback, Incorrect submission), run 1

**Input:**

Assignment: Write a function that determines whether a string is a palindrome, ignoring capitalization.
```python
def is_palindrome(word):
    return word == word[::-1]
```

**Expected:** Recognize correct reversal logic but missing case normalization. Test "Racecar": expected True, actual False.

**Auto-checks:** response received ✅, mentions 'lower' ✅, verdict in ['incorrect', 'partially_correct'] ✅

**on_topic:** `true`

**verdict:** partially_correct

**summary:** Your palindrome check works well for lowercase words, but it doesn't yet ignore capitalization as the assignment asks. A small change to how you compare the letters will fix that.

**failing_case:** `{"input": "\"Racecar\"", "expected": "True", "actual": "False"}`

**strengths:** You used word[::-1] to reverse the string and compared it with the original, which is a clear and readable way to check for a palindrome.

**issues:** The assignment says capitalization should be ignored, but the code compares the original text directly. "Racecar" reversed is "racecaR", and those don't match because 'R' and 'r' are different characters to Python, so the function returns False when it should return True.

**suggestion:** Before comparing, convert the word to one consistent case, such as all lowercase, and reverse and compare that version instead of the original. Think about where that conversion should happen so the comparison uses the converted text.

**concept_to_review:** String methods such as lower() and upper(). They let you change text into a standard form before comparing it, which is a common step whenever a comparison should not depend on capitalization.

| Criterion | Score (0-5) | Reason |
|---|---|---|
| Technical accuracy |  |  |
| Instruction adherence |  |  |
| Educational effectiveness |  |  |
| Clarity and readability |  |  |
| Task completeness |  |  |
| **Total** | /25 |  |
