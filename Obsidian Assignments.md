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
| MATH165 | Calculus I |
| CS176 | Python and Data Essentials|
| PSY120 | Psychology |
## Assignments

| Title | Due date | Priority | Class | Exam date |
| --- | --- | --- | --- | --- |
| Implement assignment data loading | 2026-12-01 | 5 | CS193 | |
| Write final project README | 2026-12-04 | 4 | CS193 | |
| Complete derivative practice | 2026-12-02 | | MATH165 | 2026-12-03 |
| Review practice exam problems | 2026-12-03 | 4 | MATH165 | 2026-12-03 |
| Create graphs for final project | 2026-12-06 | 5 | CS176 | |
| Review matplotlib documentation | 2026-12-05 | | CS176 | |
| Review unit 12 videos | 2026-11-29 | | PSY120 | |
| Study for Psychology test | 2026-12-05 | 3 | PSY120 | 2026-12-15 |
| Review Nietzsche's core ideas | 2026-11-29 | 4 | PSY120 | |
| Practice Git branching and merging | 2026-12-02 | 3 | CS193 | |
| Add final project usage examples | 2026-12-05 | | CS193 | |
| Prepare final project demonstration | 2026-12-08 | 5 | CS193 | |
| Complete integration practice problems | 2026-12-04 | 4 | MATH165 | 2026-12-10 |
| Review limits and continuity | 2026-12-06 | 2 | MATH165 | 2026-12-10 |
| Finish calculus practice final | 2026-12-09 | 5 | MATH165 | 2026-12-10 |
| Clean missing values in sample dataset | 2026-12-02 | 4 | CS176 | |
| Practice Python dictionaries and loops | 2026-12-04 | | CS176 | |
| Write summary of final project findings | 2026-12-08 | 4 | CS176 | |
| Make flashcards for memory and learning | 2026-12-03 | 2 | PSY120 | 2026-12-15 |
| Summarize research methods notes | 2026-12-07 | | PSY120 | 2026-12-15 |
| Complete psychology practice quiz | 2026-12-12 | 4 | PSY120 | 2026-12-15 |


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
