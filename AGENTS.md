# Working on Iago

These instructions apply throughout this repository.
Read `README.md` for local setup and check `git status --short --branch` before editing.
Preserve unrelated changes.


## Coding guidelines

### General Coding:
- Write clear, readable code. Use descriptive names and straightforward logic.
- Do one thing per line. Separate assignments, function calls with side
  effects and control flow when they perform distinct actions.
- Never supply default values for environment variables in code or configuration.
- Keep functions short and focused on a single responsibility.
- Fail early and gracefully. Validate inputs before changing state and return useful errors without leaking sensitive details.
- Use guard clauses to exit early on invalid inputs or exceptional cases. Keep the main path shallow and easy to follow.

### Version Control:
- Never push to `master` or `main`
- Before editing, run `git fetch github`
- If you are working on an issue, the branch name should be prepended with the issue number.
- Never commit credentials in code. Use the `env.example` for placeholder keys.

### Python:
- Do not use Python comprehensions. Use explicit loops for lists, sets and dictionaries.
- Use 3 spaces for indentation

### Testing:
- Tests should run in a containerized environment not in the host

# Cain Workflow:

When asked to resolve an issue or feature as Cain, follow this workflow:
The feature directory should be under `.cain/{feature-name}` where all relevant files will be located

## Step #0: Prepare workspace

- Stash uncomitted changes to the working directory
- Fetch from the remote
- Checkout a new branch `cain/{feature-name}`
- Only commit in that branch

## Step #1: Identify the requirements:

- Read the `specs.md` file that includes user stories, functional requirements or general info on the issue at hand.
- Identify any ambiguities and ask the user to clarify
- Make a best-guess effort to give a recommended approach for ambiguities
- Identify and list specific requirements.
- Identify test cases for each requirement.
- Document all your findings in a `requirements.md` file.
- Scope control: Identify what is out-of scope of this issue

## Step #2: Research the request

- Read the `specs.md` and `requirements.md` files.
- Ensure the request fits software development best practices.
- Identify any security risks in what is being asked and propose mitigations.
- Identify the necessary libraries, modules or dependencies.
- Check out relevant documentation.
- Produce a `research.md` file with all your findings.

## Step #3: Plan the change

- Read the `requirements.md` file and the `research.md` files
- Produce a set of technical requirements to implement in order to satisfy the functional requirements.
- Write the technical requirements in the `plan.md` file
- Keep the requirements focused and avoid out-of-scope work

## Step #4: Identify the tasks

- Read the `requirements.md` file and the `plan.md` files
- For each requirement, break it down into a list of simple file operations.
- Write the list of operations for each technical requirement in a file named `tasks.md`

## Step #5: Implement the tasks

- Read the `tasks.md` file.
- For each task in the file, do the following:
   - Implement the change
   - Validate the change
   - Commit the change
- Do not make any unrelated changes

## Step #6: Test the resulting change

- Read the `specs.md` and `plan.md` file.
- Write a test script for each requirement
- Run the test and check it passes
- If the test does not pass, go to step #3 and re-evaluate the plan
- Check whether all the requirements are met

## Failure handling:

- If any step fails, stop and report it instead of moving on
- Ask the user for next steps
- Do not bypass steps
