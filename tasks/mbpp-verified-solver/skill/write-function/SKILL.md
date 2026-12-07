---
name: write-function
description: Write a small Python function to a description so that it passes the person's test file, and save it in the module the tests import.
---

# Writing a function that passes the person's tests

The person describes a function and gives a test file of plain `assert` lines. The tests decide the details the description leaves open: the exact function name and argument order, the type of the result (a number such as `1010`, not the string `"1010"`; a string, a list, a tuple or `True`/`False` as the asserts show), and what happens at the edges.

1. Read the test file first. Its import line, `from <module> import <function>`, names the module and the function.
2. Write the function to solve the problem as described, for any input, not just the tested ones: never return values looked up from the tests.
3. Run the test file (`python test_<module>.py`, from the folder holding both files) and fix the code until every assert holds. An `==` assert holds only when the result is the same kind of value as the expected one: `1010` and `"1010"` differ, and so do a list and a tuple.

## Output format

Save the code as `<module>.py` in the working folder, the module the test file imports (`from text_tools import remove_Occ` means `text_tools.py`), defining the function under the exact name the tests use, with any helpers and imports it needs. Loading the module must not print, read input or exit. Every assert of the test file must hold when it calls the function. Leave the test file as it is.
