# volunteer-point-bank

## Subject of this application
- A pool of Volunteers who earn points by volunteering at a Non-Profit Organization
- Employees at a Non-Profit Organization who need to maintain a happy Volunteer Force

## Purpose for Volunteers 
- a Web App "Points Bank" that allows the Volunteer to check their Point Balance. (planned)

## Purpose For Staff at the Non-Profit Organization 
- a CLI that allows Staff to manage the status and point system of a volunteer force.

## How to run
- **INSTALL uv** 

[uv](https://docs.astral.sh/uv/) installs Python, creates the project's environment, and installs packages.

macOS with Homebrew:

```bash
brew install uv
```

Or use the official installer (macOS/Linux):

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Windows (PowerShell):

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```
- **SETUP PROJECT** use this command to run this project in your desired location
`uv sync`

- **CLI** `cli.py` run it with `uv run cli.py`

- **TESTS** `tests/test_core.py` run it with `uv run pytest`

## CLI Features Working Now

- Adds a new Volunteer's information to a database of Volunteers. 
- Prints a report of a Volunteer's info based on their unique Volunteer ID 

## CLI Planned Features

- Activate a Volunteer based on if they have completed the registration process
- Accepts an Hours Sheet (csv) and logs the hours volunteered
- Generates audit reports based on Volunteer activation status and completed registration steps
- Prints a report of the Volunteer's History (Hours Volunteer, Events Volunteered at, Points Earned, Points Redeemed, Items Redeemed) 

## Web App Planned Features 

- Display Volunteer Point Balance after login with a PIN

## Tests Working Now

- `tests/test_core.py` This tests proves the following:
    
    1. core can be imported
    2. init_db creates the tables needed
    3. pytest fixtures don't point the tests to the real database
    4. init_db can safely be called multiple times
    5. foreigh_keys are turned on with every connection
    6. the database rejects a volunteer who is active without a shirt_received_date
    7. get_volunteer returns non if volunteer_id doesn't exist
    8. add_volunteer saves to database correctly
    9. and the data validation in core.py is working (no blank name, dates are ISO format)

