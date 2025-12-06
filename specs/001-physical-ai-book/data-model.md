# Data Model for "AI/Spec-Driven Book on Physical AI & Humanoid Robotics"

This document formalizes the key entities for the project, as defined in the feature specification.

## Entity: Book Module
- **Description:** Represents a chapter or section of the book.
- **Attributes:**
    - `title`: string
    - `learning_objectives`: list of strings
    - `content`: Markdown text
    - `code_examples`: list of CodeExample entities
    - `mini_project`: MiniProject entity (optional)

## Entity: Code Example
- **Description:** A runnable piece of code demonstrating a concept.
- **Attributes:**
    - `language`: string (e.g., "Python")
    - `dependencies`: list of strings
    - `source_code`: string (or path to file)
    - `explanation`: Markdown text

## Entity: Curriculum
- **Description:** The overall structure of the book.
- **Attributes:**
    - `modules`: ordered list of BookModule entities

## Entity: Mini-Project
- **Description:** A small, focused assignment reinforcing concepts from foundational modules.
- **Attributes:**
    - `title`: string
    - `problem_description`: Markdown text
    - `starter_code`: path to directory
    - `solution_code`: path to directory
    - `evaluation_criteria`: list of strings

## Entity: Capstone Project
- **Description:** A comprehensive, integrative assignment for advanced topics.
- **Attributes:**
    - `title`: string
    - `problem_description`: Markdown text
    - `starter_code`: path to directory
    - `solution_code`: path to directory
    - `evaluation_criteria`: list of strings
