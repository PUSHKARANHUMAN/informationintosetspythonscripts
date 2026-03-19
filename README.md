# Sets Reasoning Script

## What this script does

This script shows how to turn **real-world structured information** into a **set-based knowledge representation** so you can do precise reasoning on it.

Instead of keeping information only as ordinary Python dictionaries and lists, it converts that information into four mathematical collections:

- **entities** — the things that exist
- **types** — what kind of thing each entity is
- **properties** — scalar facts about entities
- **relations** — links between entities or symbols

That lets you use **set operations** and simple logical rules to infer new facts rigorously.

---

## Core idea

The script treats structured information like this:

- `push` is a `student`
- `push` has skills `sets`, `logic`, `python`
- `push` completed `intro_sets` and `intro_logic`
- `proofs` is a `course`
- `proofs` requires `intro_sets` and `intro_logic`

and encodes it into mathematical facts such as:

- type fact: `(push, student)`
- relation fact: `(push, has_skill, logic)`
- relation fact: `(push, completed, intro_sets)`
- relation fact: `(proofs, requires, intro_logic)`
- property fact: `(proofs, level, 2)`

Once information is in this form, reasoning becomes a matter of applying operations like:

- **intersection** — who is in both groups?
- **subset checking** — does a student satisfy all prerequisites?
- **preimage/image of a relation** — who has a skill, and what skills does a person have?

---

## File structure

The script has five main parts.

### 1. Fact types

It defines three fact shapes:

- `TypeFact = (entity, type)`
- `PropertyFact = (entity, property, value)`
- `RelationFact = (left, relation, right)`

These are stored inside Python `set`s.

---

### 2. `SetKnowledgeBase`

This is the main data structure.

It stores:

- `entities`
- `types`
- `properties`
- `relations`

It also provides helper methods:

- `add_entity(...)`
- `add_property(...)`
- `add_relation(...)`
- `entities_of_type(...)`
- `relation_image(...)`
- `relation_preimage(...)`
- `property_values(...)`
- `relation_pairs(...)`

#### Important methods

**`relation_image(relation_name, left)`**
returns everything reachable from a source through a named relation.

Example:

- `relation_image("has_skill", "push")`
- result: `{ "sets", "logic", "python" }`

**`relation_preimage(relation_name, right)`**
returns everything that points to a given target through a named relation.

Example:

- `relation_preimage("has_skill", "logic")`
- result: `{ "push", "maya", "arjun" }`

---

### 3. `encode_records(...)`

This function translates ordinary structured records into the knowledge base.

It takes two inputs:

#### `records`
A list of real-world objects, for example students and courses.

#### `schema`
A translation map that says how fields should be encoded.

Example:

```python
schema = {
    "student": {
        "scalar_fields": {"goal": "goal"},
        "set_fields": {
            "skills": "has_skill",
            "completed_courses": "completed",
        },
    },
    "course": {
        "scalar_fields": {"level": "level"},
        "set_fields": {"prerequisites": "requires"},
    },
}
```

This means:

- `goal` becomes a property fact
- `skills` becomes relation facts using `has_skill`
- `completed_courses` becomes relation facts using `completed`
- `prerequisites` becomes relation facts using `requires`

So this record:

```python
{
    "id": "push",
    "type": "student",
    "skills": ["sets", "logic", "python"],
    "completed_courses": ["intro_sets", "intro_logic"],
    "goal": "build a learning app",
}
```

becomes:

```python
("push", "student")
("push", "goal", "build a learning app")
("push", "has_skill", "sets")
("push", "has_skill", "logic")
("push", "has_skill", "python")
("push", "completed", "intro_sets")
("push", "completed", "intro_logic")
```

---

### 4. Reasoning functions

The script includes three reasoning functions.

#### `students_with_all_skills(kb, required_skills)`
Checks whether the required skill set is a subset of a student's skills.

Mathematically:

```python
required_skills <= skills_of_student
```

So if the required skills are `{logic, python}`, the student qualifies only if both are present.

#### `eligible_students_for_course(kb, course_id)`
Finds a course's prerequisites and checks whether they are a subset of each student's completed courses.

Mathematically:

```python
prerequisites_of_course <= completed_courses_of_student
```

#### `courses_available_to_student(kb, student_id)`
Checks all courses and returns the ones whose prerequisites are already satisfied by the given student.

---

### 5. `main()` demo

The script's demo builds a small world containing:

- students
- their skills
- their completed courses
- course prerequisites
- course levels

Then it runs several queries:

1. Who knows `sets`?
2. Who knows `logic`?
3. Who knows both `sets` and `logic`?
4. Who has all skills required for a target capability?
5. Who is eligible for `proofs`?
6. Who is eligible for `discrete_math`?
7. Which courses are available to `push`?

---

## How the reasoning works

### Example 1: intersection

The script computes:

```python
know_sets = kb.relation_preimage("has_skill", "sets")
know_logic = kb.relation_preimage("has_skill", "logic")
rigorous_foundation = know_sets & know_logic
```

Interpretation:

- `know_sets` = all students who have the skill `sets`
- `know_logic` = all students who have the skill `logic`
- `&` = set intersection

So the result is the set of students who have **both** skills.

---

### Example 2: subset test for prerequisites

For a course like `proofs`, the script finds:

```python
required = kb.relation_image("requires", "proofs")
```

This gives the prerequisite set, such as:

```python
{"intro_sets", "intro_logic"}
```

Then for each student it checks:

```python
required <= kb.relation_image("completed", student)
```

That means:

- every required course must be inside the student's completed-course set

This is a rigorous logical condition, not a vague heuristic.

---

## Why this is mathematically useful

This representation gives you three important benefits.

### 1. Precision
You are forced to state exactly what exists and how things are related.

### 2. Composability
Once facts are represented as sets and relations, many questions reduce to standard operations.

### 3. Correctness of reasoning
You can reason by explicit rules like subset, membership, and intersection rather than by intuition alone.

---

## How to run it

In the terminal:

```bash
python sets_reasoning.py
```

It will print:

- the encoded world
- the type/property/relation facts
- the reasoning results

---

## How to customize it

You can adapt the same design to many domains.

### Example domains

- students, skills, prerequisites
- projects, tasks, dependencies
- companies, employees, departments
- laws, obligations, exceptions
- products, components, suppliers
- medical records, symptoms, treatments

### Steps to adapt it

1. Change the `records` data.
2. Change the `schema` mapping.
3. Add new reasoning functions.

For example, in a project-management domain you might encode:

- `(task_A, depends_on, task_B)`
- `(task_A, assigned_to, maya)`
- `(maya, role, engineer)`

Then reason about:

- which tasks are unblocked
- who is overloaded
- which milestones are feasible

---

## Limits of this script

This is a clean educational model, not a full theorem prover.

It does **not** yet handle:

- uncertainty or probability
- contradictions and inconsistency management
- quantifiers like “for all” in a general formal system
- time and state changes
- deep symbolic proof search
- natural-language parsing from messy raw text

Right now, it assumes the information is already structured.

---

## Best way to think about it

This script is a bridge between:

- **messy real-world information**, and
- **precise mathematical reasoning**

The pipeline is:

1. identify entities
2. identify properties and relations
3. encode them as facts
4. organize them into sets
5. apply logical/set-theoretic operations
6. derive conclusions

That is the core idea behind using sets and logic as foundations for rigorous reasoning.

---

## Possible next upgrades

Good next versions of this script would add:

- rule engine support (`if ... then ...` inference)
- temporal facts (`before`, `after`, `active_on_date`)
- graph export and visualization
- natural-language-to-schema conversion
- validation rules and contradiction checks
- first-order logic style predicates
- database or JSON input/output

---

## One-line summary

The script works by translating structured real-world information into **sets of entities, properties, and relations**, then using **set operations and logical conditions** to infer valid conclusions.
