# Classes and assignments

Use this note to enter assignments in Obsidian. Keep the headings and table columns below unchanged so the data has a consistent format.

## Input format

Each assignment must occupy one row in the Assignments table and have:

- **Title:** a nonempty assignment title.
- **Due date:** a real calendar date written as `YYYY-MM-DD`, such as `2026-12-04`.
- **Priority:** optional; leave the cell blank or enter a whole number from `1` (lowest) to `5` (highest). A blank priority means the intended default is `3`.
- **Exam date:** optional; enter the relevant upcoming exam as `YYYY-MM-DD`, or leave blank. Exams today or in the future boost the score; past exams do not.
- **Class:** a class code that exactly matches an entry in the Classes table, such as `CS193`.

Use one class per assignment. Do not put line breaks or the pipe character (`|`) inside a table cell. To add or remove an assignment, add or remove its entire row. Dates below are examples; replace them with your actual deadlines.

## Classes

Add your classes here before adding their assignments. Each class code must be unique.

| Class code | Class name |
| --- | --- |
| CS193 | Tools for Computer Science |
| MATH161 | Calculus I |
| ENGL106 | Writing |
| PHYS172 | Modern Mechanics |
| CHEM115 | General Chemistry |
| HIST151 | American History |

## Assignments

| Title | Due date | Priority | Class | Exam date |
| --- | --- | --- | --- | --- |
| Implement assignment data loading | 2026-12-01 | 5 | CS193 | |
| Write final project README | 2026-12-04 | 4 | CS193 | |
| Complete derivative practice | 2026-12-02 | | MATH161 | 2026-12-03 |
| Review practice exam problems | 2026-12-03 | 4 | MATH161 | 2026-12-03 |
| Draft research essay | 2026-12-05 | | ENGL106 | |
| Submit peer review notes | 2026-12-07 | 2 | ENGL106 | |
| Finish forces problem set | 2026-11-30 | 4 | PHYS172 | 2026-12-02 |
| Prepare motion lab report | 2026-12-04 | | PHYS172 | |
| Balance chemical equations | 2026-12-01 | 4 | CHEM115 | 2026-12-04 |
| Review periodic trends | 2026-12-03 | | CHEM115 | 2026-12-04 |
| Analyze primary sources | 2026-12-02 | 3 | HIST151 | |
| Outline history essay | 2026-12-06 | 2 | HIST151 | |

## Adding an assignment

Copy this row into the Assignments table and replace the placeholders:

```text
| Assignment title | YYYY-MM-DD | | CLASS_CODE | |
```

For example, a task with an explicit priority:

```text
| Finish shell scripting exercises | 2026-12-06 | 4 | CS193 | 2026-12-08 |
```

Or a task using the default priority:

```text
| Read the next chapter | 2026-12-08 | | ENGL106 | |
```

## Planner integration

The planner reads this note directly when `assignment_file` in its configuration
points to this `.md` file. It validates the tables, class codes, dates and priority
range each time it runs. Blank priority defaults to `3`. Invalid data produces an
error with no partial plan. Keep the Classes and Assignments tables in this format;
code-fenced examples elsewhere in the note are ignored.

To add or remove tasks, edit rows here and save the note. Changes appear on the
next planner run. The planner does not modify your note. No Obsidian plugin is
required. The optional Exam date column feeds the existing exam scoring weight.
Older four-column notes still work without an exam bonus. Markdown has no completion
field; JSON input still supports completion flags.
