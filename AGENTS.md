# Working on Iago

These instructions apply throughout this repository.
Read `README.md` for local setup and check `git status --short --branch` before editing.
Preserve unrelated changes.


## Coding guidelines

- Never push to master
- Before editing, run `git fetch github`
- Keep all your implementation under a branch named `{agent-name}/{branch-name}`.
- If you are working on an issue, the branch name should be prepended with the issue number.
- Write clear, readable code. Use descriptive names and straightforward logic.
- Do one thing per line. Separate assignments, function calls with side
  effects and control flow when they perform distinct actions.
- Do not use Python comprehensions. Use explicit loops for lists, sets
  and dictionaries.
- Never supply default values for environment variables in code or configuration.
- Keep functions short and focused on a single responsibility.
- Fail early and gracefully. Validate inputs before changing state and return useful errors without leaking sensitive details.
- Use guard clauses to exit early on invalid inputs or exceptional cases. Keep the main path shallow and easy to follow.

# Workflow:

## Step #1: Research the request

- Identify the requirements
- Ensure the request fits the best practices and security standards
- Check out relevant documentation


## Step #2: Plan the change

- Break down the request into a set of simple tasks that satisfy the requirements
- Compile an ordered list of tasks to be implemented

## Step #3: For each task of the plan

- Implement the change
- Validate the change
- Commit the change

## Step #4: Test the resulting change

- Write a test that covers the requirements
- Run the test and check it passes

## Step #5: Create a pull request

## Step #6: Read the feedback

- If the pull request is not accepted, read the feedback and identify the shortcomings
- Return to step #1 and 
