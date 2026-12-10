# Student Allowance Allocation

This project explores how students can make a limited allowance last until their next payment. Development starts with a Python budgeting model in Nigerian naira (NGN), supported by an academic paper draft. The intended Student Mode feature will account for essential expenses, reserves, and changes during an allowance period.

## Current status

`allocation.py` is the runnable Python prototype. On 24 November 2026, the active budgeting and spending logic developed in `allowance_allocation_jupyter_notebook.ipynb` was moved into this file. The notebook remains the testing ground for experiments and model development. The original airtime-flow code is preserved in Git history.

`app.py` is the local Streamlit interface for Student Mode. It guides a student through five profile questions—Wi-Fi access, data-use intensity, allowance reliability, commute frequency, and medical-cost coverage—before collecting the allowance and budget period. It then presents controlled allocation screens for internet, transport, emergency, and medical funds, followed by a calculated budget summary and a **Select Budget** confirmation screen. If protected allocations exceed the allowance, the interface displays an error instead of creating an invalid budget. Answers and in-progress selections are kept in Streamlit Session State during the browser session.

The notebook records the development process, while `allocation.py` contains the runnable budgeting model. Streamlit imports reusable helpers that convert profile answers, calculate category recommendation limits, validate final commitments, and calculate the daily feeding budget. The interface does not yet persist a budget, process spending, savings, or date advancement; those actions remain in the terminal prototype.

The notebook and Python script both include savings modes and day advancement. Non-reluctant savings now deducts automatically when a day's feeding allowance is released, including the first day. The student selects a rate during setup; the saved rate applies to later releases.

## Database foundation

PostgreSQL integration has begun with `database.py`, which loads connection credentials from a local `.env` file and creates a SQLAlchemy database engine. The `.env` file is ignored by Git and must never be committed. `models.py` now contains the first SQLAlchemy ORM model, `Budget`, mapping the allowance-period and savings-state fields from the PostgreSQL `budgets` table. The next database milestone is to add the category-allocation and transaction models, then save a confirmed Streamlit budget to PostgreSQL.

The intended data model will support the current categories as well as future planned balances, including enjoyment and debt repayment. Those features will be added to the application workflow only after their rules are fully defined and tested.

The program accepts an allowance, a positive whole-number period in days, and amounts to protect for internet, transport, and emergencies. It subtracts those commitments and treats the remaining balance as feeding funds. It includes category purchases, repeated-purchase limits, savings, day advancement, and JSON saving and loading.

Money calculations use Python's `Decimal`. The input loop rejects negative or nonfinite money values, invalid numeric text, and zero, negative, or fractional days. When commitments exceed the allowance, it reports the shortfall and prompts for another attempt. A fully committed allowance produces a daily budget of zero.

The Python file contains the core calculations and interactive entry point, together with the menu and persistence functions listed below.

| Function | Responsibility |
| --- | --- |
| `users_decision()` | Collect the allowance, period, and commitment amounts from the user. |
| `commitment_function(total_allowance, internet, transportation, emergency, medical)` | Validate money values and return the available balance followed by the protected total. |
| `allocation_function(balance, days)` | Check for a negative balance or nonpositive days, then return the balance divided by days. |
| `calculate_recommendations(wifi_available, data_intensity, allowance_reliability, transportation_rate, medical_coverage)` | Convert survey answers into Boolean and rate values that later recommendation calculations can use. |
| `allowance_allocation()` | Start the saved-budget menu when running the script. |

An invalid budget setup repeats the setup prompts. An invalid spending request returns to the session menu. The calculation functions accept supplied values for reuse in experiments. The script starts through an `if __name__ == "__main__"` guard, so importing it defines the functions without prompting for input.

The Word document contains the developing academic paper. A rule for distributing rounding remainders across days is pending. Whole-number days and finite money values are validated through the interactive flow; the standalone daily-budget function currently checks only negative balances and nonpositive days.

## Category purchases and persistence

The category purchase menu and local JSON saving developed in the notebook are now also available in `allocation.py`. The notebook remains the testing ground for further model development.

| Function | Responsibility |
| --- | --- |
| `spending_function(category_balances, daily_limits, budget_state=None)` | Validate a simulated purchase and update the selected category and its remaining daily availability. |
| `user_menu(category_balances=None, daily_limits=None, budget_state=None)` | Set up or resume a budget, process daily savings, and offer balance, purchase, and plan-change actions. |
| `save_balances(category_balances, daily_limits, file_path, budget_state=None)` | Save balances, daily availability, rates, and budget state as JSON. |
| `load_balances(file_path, budget_state=None)` | Validate and restore balances and optional budget state, including saved rates. |
| `saved_budget_menu(file_path)` | Start or resume a budget, then save the results when the session menu exits. |

Each purchase reduces only its selected category and today's availability for that category. Emergency funds remain reserved. Invalid requests and cancelled purchases preserve balances. Reopening today's save preserves the remaining daily limits, preventing a restart from granting another full daily allowance.

Daily availability for feeding, internet, and transport is calculated from each category's allocation and the budget period, rounded down to the nearest kobo. Purchase amounts must be positive, finite, within the remaining limit, and have at most two decimal places. Purchases are recorded as local simulations.

Saving currently happens when the budget menu exits. A new budget replaces the existing single-user save after that session. Both versions use Nigeria calendar dates and process elapsed budget days. Automatic saving after each purchase, transaction history, and multi-user support remain pending. Daily releases are processed when the program runs or resumes; the local prototype has no background service.

### Profile-based recommendations and medical reserves

The notebook and `allocation.py` ask about Wi-Fi access, data-use intensity, allowance reliability, commute frequency, and medical-cost coverage before setting up a budget. They use those answers and allowance bands to recommend internet, transport, emergency, and medical allocations. The current figures are prototype planning assumptions, not live telecom tariffs or financial advice.

Internet recommendations use a base allowance-band estimate and adjust it for Wi-Fi availability and data intensity. Students can choose an amount up to the displayed maximum, while input validation prevents an amount above that ceiling. Transport, emergency, and medical recommendations similarly show a recommended amount and a controlled maximum.

Medical money is a protected category balance. It is not released as a daily limit: a student may record an eligible medical purchase up to the full remaining medical reserve in one transaction. It is saved in JSON as `medical`; older saves that lack this field load it as zero. This behaviour is implemented in the notebook and runnable script. Streamlit now collects a controlled medical allocation, but its spending screen remains pending.

## Savings and day advancement

Each account has one active savings mode and one accumulated savings balance.

| Mode | Rule |
| --- | --- |
| Reluctant Saver | Move unused feeding availability into savings when the day closes. The next day receives its usual allowance, subject to available funds and final-day rounding. |
| Non-reluctant Saver | Automatically deduct the selected rate at each daily feeding release before spending. Small saves 10%, Medium saves 20%, and Hardcore saves 30% of the original daily feeding allowance. Unused feeding availability carries forward. |

For an original daily feeding allowance of ₦4,000, automatic savings is ₦400, ₦800, or ₦1,200, leaving ₦3,600, ₦3,200, or ₦2,800 from the new daily allowance available for feeding. Carryover does not change the percentage base. Deductions are rounded down to kobo. Each transfer reduces feeding funds and daily availability, then increases savings by the same amount. A processed-date record prevents another deduction on the same day, including after reopening. A zero daily feeding allowance produces a zero deduction.

Mode and rate changes take effect the following day. The old day closes under its existing mode, then the next day's mode and rate are activated before its automatic savings deduction. Internet availability carries forward; transport currently follows the same carryover rule. Daily releases increase availability within existing category balances. Day advancement handles elapsed days, prevents repeated closing, and ends releases when the allowance period finishes. The final day makes category rounding remainders available; the savings percentage base remains the original daily allowance.

| Function | Responsibility |
| --- | --- |
| `budget_today()` | Return today's Nigeria calendar date using UTC+1. |
| `choose_savings_mode()` | Select the active savings method during setup. |
| `choose_savings_rate()` | Select Small 10%, Medium 20%, or Hardcore 30% for automatic daily deductions. |
| `schedule_savings_mode(budget_state, new_mode, today=None, new_rate=None)` | Record a mode or rate change for the following day. |
| `savings_allocation(category_balances, daily_limits, budget_state, today=None)` | Apply the day's automatic non-reluctant deduction once, using the saved rate without prompting for a contribution. |
| `advance_budget_day(category_balances, daily_limits, budget_state, today=None)` | Process day closing, carryover, mode changes, and remaining days. |

The menu passes `budget_state` explicitly alongside balances and limits. JSON saves include `finances.savings`, original daily allowances, `savings_rate`, `pending_savings_rate`, active and pending modes, remaining days, and `last_savings_date`/`last_closed_date`. Rates are saved as decimal strings.

Earlier manual-savings saves with budget metadata are migrated without an extra deduction for their already-open day. On resume, the student selects a rate for future daily releases, including any scheduled switch into non-reluctant mode. Earlier files with no budget metadata still have readable balances, but lack the original daily amounts needed for savings; keep a backup before replacing such a save.

## Run the prototype

From the project folder, run the program with Python 3.

```sh
python allocation.py
```

The script requires Python 3.10 or later for `match` cases and uses only the standard library. Choose a new budget or resume today's save, then use the menu to view balances or record category purchases. Exit the session menu to save to `saved_balance.json` in the current working directory.

### Run the Student Mode interface

Install Streamlit once in the Python environment used for the project:

```sh
python -m pip install streamlit
```

Then start the local interface:

```sh
python -m streamlit run app.py
```

Streamlit opens the prototype in a local browser tab. Complete the screens in this order:

1. Answer the five profile questions about Wi-Fi, data use, allowance reliability, transport, and medical cover.
2. Enter the allowance amount and the number of days it must last.
3. Review each recommended amount and choose a controlled allocation for internet, transport, emergency, and medical needs.
4. Read the final budget summary, including the protected total, feeding balance, and daily feeding budget.
5. Select Budget to confirm the proposed budget.
6. Proceed to the spending screen to view category balances and record expenses under feeding, internet, transport, emergency, medical, and enjoyment.

The app prevents a category allocation above its displayed maximum. If the combined protected allocations exceed the allowance, it shows an error instead of creating an invalid budget. 
Confirmed budgets and their category allocations are persisted in PostgreSQL through SQLAlchemy. Spending operations are handled through the budget service, which validates purchases, updates category balances, and records transaction details.

The database connection uses credentials loaded from a local .env file. This file is excluded from Git and must never be committed.

Savings and day advancement are implemented in the underlying Python model but have not yet been integrated into the Streamlit workflow.
For notebook experiments, use the following workflow.

Open `allowance_allocation_jupyter_notebook.ipynb` in Jupyter or VS Code with the Python and Jupyter extensions. Select a Python kernel and run the import and function-definition cells in order. The standalone `print(user_menu())` cell is an interactive experiment without JSON saving. For a saved session, run the following command in a new cell.

```python
saved_budget_menu()
```

Choose a new budget or resume a saved budget. During setup, select a savings mode and, for non-reluctant mode, an automatic rate. The session menu displays balances and daily availability, records simulated purchases, schedules mode or rate changes, and exits to save. Automatic savings is processed before purchases are allowed. Resuming processes elapsed days. The default save is `saved_balance.json` in the kernel's working directory. An alternative path can be supplied as `saved_budget_menu("my_budget.json")`.

Restarting the kernel clears definitions, so rerun the definition cells before starting another session. Earlier worked examples are currently commented out. The active code uses Python's standard library.

For an allowance of ₦80,000 over 31 days, with ₦5,000 for internet, ₦10,000 for transport, and a ₦5,000 emergency reserve, the prototype protects ₦20,000 and calculates a daily budget of ₦1,935.48 from the remaining ₦60,000.

## Verification

On 7 December 2026, two manual verification scripts, test_database.py and test_budget_service.py, executed successfully. The database checks confirmed the SQLAlchemy relationships between users, budgets, category allocations, and transactions. The budget-service checks confirmed successful budget creation and retrieval, including eight category allocations, and successful deletion of the temporary test budget. These were manual verification scripts; no automated pytest tests were discovered.

On 29 November 2026, the synchronized notebook and allocation.py model parsed successfully. Checks confirmed that a full medical-reserve purchase reduces only the medical balance, leaves daily limits unchanged, and preserves normal daily-limit behaviour for a feeding purchase. JSON checks confirmed that a medical-enabled budget resumes correctly and an older save without medical loads the category as zero. A simulated setup also confirmed that the profile questions create the expected medical category and daily limits.

On 25 November 2026, all 56 checks passed for the automatic-savings correction across both notebook and script. The 34 savings and integration checks covered function parity, import safety, all three first-day rates, duplicate prevention, daily deductions excluding carryover, reluctant leftovers, switches in both directions, next-day rate changes, missed days, period end, zero feeding allowances, invalid rates, insufficient funds, complete menus, save/resume, next-day resume, and migration of earlier manual-savings saves. Another 22 checks covered purchase validation, cancellation, category-specific debits, missing/corrupt saves, full notebook execution, and the script entry point.

On 25 November 2026, all 23 checks passed against the saved notebook executed in a fresh namespace. They covered all three voluntary rates, duplicate contributions, cancellation and invalid choices, insufficient funds, the original daily percentage base, reluctant day closing, carryover, scheduled mode changes, missed days, final-day handling, backward dates, invalid purchases, complete menu sessions, save/resume, next-day resumption, missing and corrupt files, and legacy balances. Simulated inputs, explicit dates, and temporary files were used. The personal balance-guide Markdown cell was removed before testing and publishing.

The earlier Python migration was checked against its matching notebook milestone using simulated new-budget and resumed-budget sessions. The checks compared prompts, outputs, and saved balances, including a rejected repeat purchase. Additional checks covered import behaviour and invalid save files.

On 24 November 2026, eleven purchase and menu checks passed for the new notebook flow. They covered category-specific deductions, repeated overspending, invalid choices and amounts, cancellation, zero availability, and a complete menu session. Seven additional persistence checks passed, covering exact decimal round trips, resumed purchases, retained daily limits, new saves, missing files, corrupt files, and rejection of previous-day saves. Temporary files were used for these checks.

Earlier on 24 November 2026, five scenarios compared the script's prompts and outputs with the notebook logic at the migration milestone. They covered a valid purchase, spending retries, setup retries, a shortfall retry, and a fully committed allowance with zero spending. All five matched, allowing for a spelling correction in the shortfall message. A separate check confirmed that importing the script does not prompt for input.

On 23 November 2026, eight scripted checks executed the refactored notebook code in fresh namespaces with simulated input. They covered a funded budget, a fully committed allowance, invalid money text, zero days, fractional days, a shortfall followed by a valid attempt, a nonfinite allowance, and a negative commitment. All eight passed. The checks were run during development and are not yet stored as a test suite in the repository. They verified the input and calculation flow. Evaluation of student outcomes remains pending.

## Version 1 scope(v1.0)

| Deliverable | Completion criteria |
| --- | --- |
| Python program | Accept a budget and budget period, produce an NGN allocation, and handle invalid inputs and shortfalls. Simulate any spending recorded through the program. |
| Allocation model | Document inputs, category priorities, rounding, and shortfall rules. Account for the full budget and explain each recommendation. |
| Evaluation | Compare the proposed rules with a simple fixed-percentage baseline using documented synthetic scenarios. Measure essential expenses covered, reserve targets met, and budget violations. Record assumptions and limitations. |
| Academic paper draft | Describe the research question, related work, model, evaluation, results, and limitations. Include instructions to reproduce results from a tagged version. |

Starter research question: How does a priority-based allocation rule compare with a fixed-percentage split on essential-expense coverage and emergency-reserve funding across different student budgets?

## Version 1.5 scope(v1.5)

| Deliverable | Completion criteria |
| --- | --- |
| Allocation model | Accept a student's allowance and budget period, generate NGN category allocations, enforce daily spending limits, and handle invalid inputs, shortfalls, and rounding. Document allocation priorities and recommendation rules. |
| Student Mode interface | Provide a Streamlit workflow for student profiling, allowance entry, allocation recommendations, budget review, confirmation, and category-based spending. |
| Database integration | Persist users, confirmed budgets, category allocations, and spending transactions in PostgreSQL through SQLAlchemy. Keep database credentials outside the repository using environment variables. |
| Spending management | Validate purchases against available category balances and applicable daily limits. Deduct spending from the appropriate category and record transaction details. |
| Savings and day advancement | Support the defined savings modes, scheduled savings deductions, unused daily allowance handling, and date advancement without duplicate deductions. Integrate these rules into the application workflow. |
| Evaluation | Compare the proposed allocation rules with a fixed-percentage baseline using documented synthetic student scenarios. Measure essential expenses covered, reserve targets met, and budget violations. Record assumptions and limitations. |
| Academic paper draft | Describe the research question, related work, model design, implementation, evaluation, results, and limitations. Include instructions for reproducing the evaluation. |

Starter research question: How does a priority-based, dynamically managed allowance allocation model compare with a fixed-percentage allocation baseline in maintaining essential-expense coverage and funding reserves across different student budget scenarios?

## Progress log

| Date | Progress | Next step |
| --- | --- | --- |
| 2026-11-17 | Copied the original prototype into the project and documented its current behavior and proposed scope. | Define the budget period, category priorities, and what the model should do when the allowance cannot cover essentials. |
| 2026-11-20 | Added the initial daily-budget notebook and academic paper draft to GitHub. | Develop the commitment allocation logic. |
| 2026-11-22 | Verified and pushed commitment calculations and input retry handling in commit `401a414`. All eight scripted checks passed. | Pass explicit inputs into the calculation functions and separate interactive prompts from calculations. |
| 2026-11-23 | Separated input collection from both calculation functions and restored the outer retry loop in commit `fbc5cf5`. All eight scripted checks passed after the refactor. | Build a spending-update function and recalculate the daily budget after a day of spending. |
| 2026-11-24 | Added validated feeding expenses, separate spending retries, and remaining-balance calculations in the notebook. Moved the active logic into an organized, runnable `allocation.py` with an import-safe entry point. Five comparison scenarios and an import check passed. | Represent category balances together, then add a menu and persistence. |
| 2026-11-24 | Added notebook category purchases, repeated-purchase limits, balance menus, and same-day JSON saving and loading in commit `70e3d6b`. Eleven purchase/menu checks and seven persistence checks passed. | Define day advancement and carryover, then migrate the verified notebook additions into the Python program. |
| 2026-11-24 | Migrated the notebook's category purchase and persistence functions into `allocation.py`, retaining the simple loops and match cases. | Define day advancement and carryover. |
| 2026-11-25 | Added notebook savings modes, once-per-day voluntary contributions, carryover, scheduled mode changes, day advancement, and persistent savings state. Removed the personal Markdown guide and pushed commit `66fe44d` after all 23 checks passed. | Migrate and verify the savings milestone in the Python program. |
| 2026-11-25 | Corrected non-reluctant savings to deduct automatically at each daily release, including setup. Stored rates and processing dates, removed the manual contribution action, and synchronized the notebook and Python program. | Continue testing complete allowance periods before the demonstration interface. |
| 2026-11-28 | Added `app.py`, the first local Streamlit interface for Student Mode. It collects an allowance and allowance period in a submitted browser form. | Connect the setup form to the reusable commitment and allocation functions. |
| 2026-11-29 | Added profile questions and controlled recommendations for internet, transport, emergency, and medical funds. Added a protected medical balance that can be spent as a full reserve without a daily limit, verified its purchase and save/resume behaviour, and synchronized the runnable `allocation.py` model. | Connect the Streamlit setup form to the reusable recommendation and allocation functions. |
| 2026-11-30 | Added a five-step Streamlit profile survey, stored answers in Session State, collected allowance details after survey completion, and connected the form to a reusable survey-conversion helper in `allocation.py`. | Build the browser allocation questions and generate the final budget summary. |
| 2026-12-02 | Added Streamlit allocation screens for internet, transport, emergency, and medical funds. The interface now uses reusable recommendation limits, validates the final commitment set, and displays the protected total, feeding balance, and daily feeding budget. Added an immediate rerun after allowance submission so the form cleanly changes to the internet-allocation screen, and error handling for allocations that exceed the available allowance. | Connect the completed browser budget to persistent balances and a spending screen. |
| 2026-12-06 | Added a **Select Budget** action after the Streamlit budget summary. The user now receives a clear confirmation screen after choosing the proposed budget. | Create browser-side category balances from the confirmed budget, then build the spending screen. |
| 2026-12-06 | Began PostgreSQL integration with an environment-variable-based connection module and Git protection for local credentials. | Complete the SQLAlchemy models and persist confirmed budgets. |
| 2026-12-06 | Added the initial SQLAlchemy `Budget` model, including the allowance-period and savings-state fields mapped from PostgreSQL. | Create the category-allocation model. |
| 2026-12-07 | Expanded the SQLAlchemy architecture with `User`, `Budget`, `CategoryAllocation`, and `Transaction` models. Added `budget_service.py` to handle confirmed-budget creation, budget retrieval, and spending operations. | Connect the database-backed budget service to the Streamlit interface and verify spending operations. |
| 2026-12-07 | Integrated confirmed-budget creation and category-balance retrieval into the Streamlit workflow. Added a spending interface for feeding, internet, transport, emergency, medical, and enjoyment expenses. | Verify spending validation, category balance updates, and transaction persistence. |
| 2026-12-07 | Successfully executed `test_database.py` and `test_budget_service.py` as manual verification scripts. Confirmed user-budget-allocation-transaction relationships, successful budget creation and retrieval with eight allocations, and test-budget deletion. | Integrate savings and day advancement into Streamlit, then develop transaction history. |

## Planned development

Next, connect the completed Streamlit budget to persistent category balances and a browser spending screen. Later stages will address transaction history, debt repayment deadlines, delayed allowances, and evaluation against a baseline. A database and a simulated web interface are planned to demonstrate Student Mode as a potential feature for an established financial platform. AI-assisted prediction is an upcoming research direction. Functions remain together while these responsibilities develop.

## GitHub workflow

Track the program, model, evaluation, and paper as GitHub issues. Commit each completed change with a message that describes the outcome. Update this log at milestones with what changed, how it was checked, and any assumptions that affect later work. Tag releases so the paper can reference the exact version used for its results. Push stuff
