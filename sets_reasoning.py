from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Mapping, Sequence, Set, Tuple

Primitive = str | int | float | bool
TypeFact = Tuple[str, str]
PropertyFact = Tuple[str, str, Primitive]
RelationFact = Tuple[str, str, str]


@dataclass
class SetKnowledgeBase:
    entities: Set[str] = field(default_factory=set)
    types: Set[TypeFact] = field(default_factory=set)
    properties: Set[PropertyFact] = field(default_factory=set)
    relations: Set[RelationFact] = field(default_factory=set)

    def add_entity(self, entity_id: str, entity_type: str) -> None:
        self.entities.add(entity_id)
        self.types.add((entity_id, entity_type))

    def add_property(self, entity_id: str, name: str, value: Primitive) -> None:
        self.properties.add((entity_id, name, value))

    def add_relation(self, left: str, name: str, right: str) -> None:
        self.relations.add((left, name, right))

    def entities_of_type(self, entity_type: str) -> Set[str]:
        return {entity for entity, typ in self.types if typ == entity_type}

    def relation_image(self, relation_name: str, left: str) -> Set[str]:
        return {right for src, rel, right in self.relations if src == left and rel == relation_name}

    def relation_preimage(self, relation_name: str, right: str) -> Set[str]:
        return {left for left, rel, dst in self.relations if rel == relation_name and dst == right}

    def property_values(self, entity_id: str, property_name: str) -> Set[Primitive]:
        return {
            value
            for entity, name, value in self.properties
            if entity == entity_id and name == property_name
        }

    def relation_pairs(self, relation_name: str) -> Set[Tuple[str, str]]:
        return {(left, right) for left, rel, right in self.relations if rel == relation_name}

    def print_facts(self) -> None:
        print("\nENTITIES")
        print(sorted(self.entities))
        print("\nTYPES")
        print(sorted(self.types))
        print("\nPROPERTIES")
        print(sorted(self.properties))
        print("\nRELATIONS")
        print(sorted(self.relations))


def encode_records(
    records: Sequence[Mapping[str, Any]],
    schema: Mapping[str, Mapping[str, Mapping[str, str]]],
) -> SetKnowledgeBase:
    kb = SetKnowledgeBase()

    for record in records:
        if "id" not in record or "type" not in record:
            raise ValueError(f"Each record must contain 'id' and 'type': {record}")

        entity_id = str(record["id"])
        entity_type = str(record["type"])
        kb.add_entity(entity_id, entity_type)

        type_schema = schema.get(entity_type, {})
        scalar_fields = type_schema.get("scalar_fields", {})
        set_fields = type_schema.get("set_fields", {})

        for field_name, property_name in scalar_fields.items():
            if field_name in record:
                value = record[field_name]
                if not isinstance(value, (str, int, float, bool)):
                    raise TypeError(
                        f"Scalar field '{field_name}' for '{entity_id}' must be a primitive, got {type(value).__name__}"
                    )
                kb.add_property(entity_id, property_name, value)

        for field_name, relation_name in set_fields.items():
            if field_name in record:
                values = record[field_name]
                if not isinstance(values, Sequence) or isinstance(values, (str, bytes)):
                    raise TypeError(
                        f"Set field '{field_name}' for '{entity_id}' must be a non-string sequence"
                    )
                for value in values:
                    kb.add_relation(entity_id, relation_name, str(value))

    return kb


def students_with_all_skills(kb: SetKnowledgeBase, required_skills: Set[str]) -> Set[str]:
    students = kb.entities_of_type("student")
    return {
        student
        for student in students
        if required_skills <= kb.relation_image("has_skill", student)
    }


def eligible_students_for_course(kb: SetKnowledgeBase, course_id: str) -> Set[str]:
    required = kb.relation_image("requires", course_id)
    students = kb.entities_of_type("student")
    return {
        student
        for student in students
        if required <= kb.relation_image("completed", student)
    }


def courses_available_to_student(kb: SetKnowledgeBase, student_id: str) -> Set[str]:
    completed = kb.relation_image("completed", student_id)
    courses = kb.entities_of_type("course")
    return {
        course
        for course in courses
        if kb.relation_image("requires", course) <= completed
    }


def main() -> None:
    # Real-world information, written in a structured form.
    records = [
        {
            "id": "push",
            "type": "student",
            "skills": ["sets", "logic", "python"],
            "completed_courses": ["intro_sets", "intro_logic"],
            "goal": "build a learning app",
        },
        {
            "id": "maya",
            "type": "student",
            "skills": ["logic", "writing"],
            "completed_courses": ["intro_logic"],
            "goal": "technical communication",
        },
        {
            "id": "arjun",
            "type": "student",
            "skills": ["sets", "logic", "python", "algorithms"],
            "completed_courses": ["intro_sets", "intro_logic", "proofs"],
            "goal": "formal systems engineering",
        },
        {
            "id": "intro_sets",
            "type": "course",
            "prerequisites": [],
            "level": 1,
        },
        {
            "id": "intro_logic",
            "type": "course",
            "prerequisites": [],
            "level": 1,
        },
        {
            "id": "proofs",
            "type": "course",
            "prerequisites": ["intro_sets", "intro_logic"],
            "level": 2,
        },
        {
            "id": "discrete_math",
            "type": "course",
            "prerequisites": ["proofs"],
            "level": 3,
        },
    ]

    # This schema says how to translate real-world fields into set-theoretic facts.
    # - scalar_fields become property facts: (entity, property, value)
    # - set_fields become relation facts: (entity, relation, target)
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

    kb = encode_records(records, schema)

    print("=== WORLD ENCODED AS SETS ===")
    kb.print_facts()

    know_sets = kb.relation_preimage("has_skill", "sets")
    know_logic = kb.relation_preimage("has_skill", "logic")
    rigorous_foundation = know_sets & know_logic

    print("\n=== SET-BASED REASONING ===")
    print("Students who know sets:", sorted(know_sets))
    print("Students who know logic:", sorted(know_logic))
    print("Students who know both sets and logic:", sorted(rigorous_foundation))

    required_for_agent_building = {"logic", "python"}
    print(
        "Students with all skills",
        required_for_agent_building,
        ":",
        sorted(students_with_all_skills(kb, required_for_agent_building)),
    )

    print(
        "Students eligible for 'proofs':",
        sorted(eligible_students_for_course(kb, "proofs")),
    )
    print(
        "Students eligible for 'discrete_math':",
        sorted(eligible_students_for_course(kb, "discrete_math")),
    )
    print(
        "Courses currently available to 'push':",
        sorted(courses_available_to_student(kb, "push")),
    )


if __name__ == "__main__":
    main()
