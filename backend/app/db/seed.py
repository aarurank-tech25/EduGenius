"""Seed script for EduGenius database."""
from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models import (
    Assessment,
    Course,
    InstructorProfile,
    Lesson,
    Module,
    Question,
    Skill,
    StudentProfile,
    User,
    UserRole,
)


def seed_database(db: Session) -> None:
    """Populate initial demo/production-ready seed data if database is empty."""
    if db.query(User).first() is not None:
        return

    # 1. Users
    admin = User(
        email="admin@edugenius.ai",
        full_name="Platform Admin",
        hashed_password=get_password_hash("Admin@1234"),
        role=UserRole.ADMIN,
    )
    instructor = User(
        email="instructor@edugenius.ai",
        full_name="Dr. Elena Vance",
        hashed_password=get_password_hash("Instructor@1234"),
        role=UserRole.INSTRUCTOR,
    )
    student = User(
        email="student@edugenius.ai",
        full_name="Alex Rivera",
        hashed_password=get_password_hash("Student@1234"),
        role=UserRole.STUDENT,
    )
    db.add_all([admin, instructor, student])
    db.flush()

    db.add(
        InstructorProfile(
            user_id=instructor.id,
            expertise="Machine Learning, Python, Data Engineering",
            bio="Senior AI educator with 10+ years of experience building scalable ML systems.",
            organization="EduGenius Academy",
        )
    )
    db.add(
        StudentProfile(
            user_id=student.id,
            skill_level="beginner",
            learning_goals="Master Python, Machine Learning, and Full-Stack Web Development",
            interests="Python, Machine Learning, Data Science, React",
            preferred_pace="moderate",
            bio="Aspiring AI engineer building strong fundamentals.",
        )
    )

    # 2. Skills
    skills_data = [
        ("Python", "Programming", "Core Python syntax, data structures, and OOP"),
        ("Machine Learning", "AI & Data Science", "Supervised and unsupervised learning with scikit-learn"),
        ("Data Structures", "Computer Science", "Arrays, trees, graphs, and algorithmic complexity"),
        ("SQL & Databases", "Data Engineering", "Relational modeling, PostgreSQL, and query optimization"),
        ("React & TypeScript", "Web Development", "Modern frontend engineering with React and TypeScript"),
    ]
    for name, category, desc in skills_data:
        db.add(Skill(name=name, category=category, description=desc))

    # 3. Courses, Modules, Lessons
    courses_spec = [
        {
            "title": "Python Foundations for AI & Data Science",
            "description": "Build a rock-solid foundation in Python programming, data structures, functions, and clean code practices.",
            "category": "Programming",
            "level": "beginner",
            "tags": "python,programming,fundamentals,data structures",
            "estimated_hours": 6.0,
            "modules": [
                (
                    "Python Core & Control Flow",
                    "Variables, types, loops, and functions.",
                    [
                        ("Variables, Types, and Expressions", "Learn Python's dynamic typing, numeric types, strings, and f-strings.", "https://www.youtube.com/watch?v=kqtD5dpn9C8", "https://docs.python.org/3/tutorial/introduction.html", 20),
                        ("Control Flow and Functions", "Master if/elif/else, loops, list comprehensions, and reusable functions.", "https://www.youtube.com/watch?v=9Os0o3wzS_I", "https://docs.python.org/3/tutorial/controlflow.html", 25),
                    ],
                ),
                (
                    "Data Structures & OOP",
                    "Lists, dictionaries, sets, and object-oriented programming.",
                    [
                        ("Lists, Dicts, and Sets", "Choose the right built-in collection for fast lookups and clean transformations.", "https://www.youtube.com/watch?v=W8KRzm-HUcc", "https://docs.python.org/3/tutorial/datastructures.html", 25),
                        ("Classes and Objects", "Design modular classes with methods, properties, and inheritance.", "https://www.youtube.com/watch?v=ZDa-Z5JzLYM", "https://docs.python.org/3/tutorial/classes.html", 30),
                    ],
                ),
            ],
        },
        {
            "title": "Applied Machine Learning with Scikit-Learn",
            "description": "Train, evaluate, and deploy supervised and unsupervised machine learning models using Python and Scikit-Learn.",
            "category": "AI & Data Science",
            "level": "intermediate",
            "tags": "machine learning,scikit-learn,python,ai,regression,classification",
            "estimated_hours": 8.5,
            "modules": [
                (
                    "Supervised Learning Essentials",
                    "Linear regression, logistic regression, and decision trees.",
                    [
                        ("Train/Test Split & Cross-Validation", "Prevent data leakage and evaluate generalization properly.", "https://www.youtube.com/watch?v=fSytzGwwBVw", "https://scikit-learn.org/stable/modules/cross_validation.html", 25),
                        ("Classification & Metrics", "Understand precision, recall, F1-score, and ROC-AUC.", "https://www.youtube.com/watch?v=85dtiMz9tSo", "https://scikit-learn.org/stable/modules/model_evaluation.html", 30),
                    ],
                ),
                (
                    "Feature Engineering & Pipelines",
                    "Build reproducible ML pipelines.",
                    [
                        ("Scaling, Encoding, and Pipelines", "Use ColumnTransformer and Pipeline to keep preprocessing leak-free.", "https://www.youtube.com/watch?v=0B5eIE_1vpU", "https://scikit-learn.org/stable/modules/compose.html", 30),
                    ],
                ),
            ],
        },
        {
            "title": "PostgreSQL & Relational Database Design",
            "description": "Design normalized schemas, write efficient SQL queries, and manage indexes and constraints.",
            "category": "Data Engineering",
            "level": "beginner",
            "tags": "sql,postgresql,database,normalization,indexes",
            "estimated_hours": 5.0,
            "modules": [
                (
                    "Schema Design & Normalization",
                    "Primary keys, foreign keys, and 3NF.",
                    [
                        ("Tables, Keys, and Relationships", "Model one-to-many and many-to-many relationships cleanly.", "https://www.youtube.com/watch?v=ztHopE5Wnpc", "https://www.postgresql.org/docs/current/ddl-constraints.html", 20),
                        ("Indexing & Query Performance", "Use B-tree indexes and EXPLAIN ANALYZE to speed up queries.", "https://www.youtube.com/watch?v=-qNSXK7s7_w", "https://www.postgresql.org/docs/current/indexes.html", 25),
                    ],
                ),
            ],
        },
        {
            "title": "Modern React & TypeScript Engineering",
            "description": "Build type-safe, accessible, and responsive web applications with React, TypeScript, and Tailwind CSS.",
            "category": "Web Development",
            "level": "intermediate",
            "tags": "react,typescript,frontend,tailwind,web development",
            "estimated_hours": 7.0,
            "modules": [
                (
                    "Type-Safe Components & Hooks",
                    "Props, state, effects, and custom hooks.",
                    [
                        ("Typing Props and State", "Use TypeScript interfaces and generics for resilient React components.", "https://www.youtube.com/watch?v=TPACABQTHvM", "https://react.dev/learn/typescript", 25),
                        ("Data Fetching & Error Boundaries", "Handle loading, empty, and error states cleanly in production UIs.", "https://www.youtube.com/watch?v=00lxm_doFYw", "https://react.dev/reference/react", 25),
                    ],
                ),
            ],
        },
    ]

    created_courses = []
    for c_spec in courses_spec:
        course = Course(
            title=c_spec["title"],
            description=c_spec["description"],
            category=c_spec["category"],
            level=c_spec["level"],
            tags=c_spec["tags"],
            estimated_hours=c_spec["estimated_hours"],
            instructor_id=instructor.id,
        )
        db.add(course)
        db.flush()
        created_courses.append(course)

        for m_idx, (m_title, m_desc, lessons) in enumerate(c_spec["modules"], start=1):
            mod = Module(course_id=course.id, title=m_title, description=m_desc, order_index=m_idx)
            db.add(mod)
            db.flush()
            for l_idx, (l_title, l_content, v_url, r_url, dur) in enumerate(lessons, start=1):
                db.add(
                    Lesson(
                        module_id=mod.id,
                        title=l_title,
                        content=l_content,
                        video_url=v_url,
                        resource_url=r_url,
                        duration_minutes=dur,
                        order_index=l_idx,
                    )
                )

    # 4. Assessments & Questions
    initial_assessment = Assessment(
        title="Initial Skill Diagnostic Assessment",
        description="Evaluate your current proficiency across Python, Machine Learning, SQL, and Web Development to personalize your learning path.",
        topic="General Diagnostic",
        difficulty="beginner",
        is_initial=True,
        course_id=None,
    )
    db.add(initial_assessment)
    db.flush()

    diagnostic_questions = [
        (
            "Python",
            "Which Python data structure provides O(1) average-case lookup by key?",
            "List",
            "Tuple",
            "Dictionary",
            "Linked List",
            "C",
            "Python dictionaries use hash tables, providing O(1) average-case key lookup.",
        ),
        (
            "Python",
            "What does a list comprehension `[x * 2 for x in range(3)]` produce?",
            "[0, 2, 4]",
            "[2, 4, 6]",
            "[0, 1, 2]",
            "[1, 2, 3]",
            "A",
            "range(3) yields 0, 1, 2, so multiplying each by 2 produces [0, 2, 4].",
        ),
        (
            "Machine Learning",
            "Why do we split data into training and test sets?",
            "To make training faster",
            "To evaluate how well the model generalizes to unseen data",
            "To increase the number of features",
            "To remove missing values",
            "B",
            "A held-out test set measures generalization performance on unseen data.",
        ),
        (
            "SQL & Databases",
            "Which SQL constraint ensures that values in a column match a primary key in another table?",
            "UNIQUE",
            "CHECK",
            "FOREIGN KEY",
            "NOT NULL",
            "C",
            "A FOREIGN KEY enforces referential integrity between two tables.",
        ),
        (
            "React & TypeScript",
            "In React, which hook is used to manage local component state?",
            "useEffect",
            "useState",
            "useMemo",
            "useRef",
            "B",
            "useState declares a state variable and its setter function in a functional component.",
        ),
    ]

    for topic, prompt, a, b, c, d, correct, exp in diagnostic_questions:
        db.add(
            Question(
                assessment_id=initial_assessment.id,
                topic=topic,
                prompt=prompt,
                option_a=a,
                option_b=b,
                option_c=c,
                option_d=d,
                correct_option=correct,
                explanation=exp,
            )
        )

    python_quiz = Assessment(
        title="Python Foundations Quiz",
        description="Test your understanding of Python core syntax and data structures.",
        topic="Python",
        difficulty="beginner",
        is_initial=False,
        course_id=created_courses[0].id,
    )
    db.add(python_quiz)
    db.flush()

    db.add_all(
        [
            Question(
                assessment_id=python_quiz.id,
                topic="Python",
                prompt="Which keyword is used to define a function in Python?",
                option_a="func",
                option_b="define",
                option_c="def",
                option_d="function",
                correct_option="C",
                explanation="Python uses the `def` keyword to define functions.",
            ),
            Question(
                assessment_id=python_quiz.id,
                topic="Python",
                prompt="Which collection type in Python is immutable?",
                option_a="List",
                option_b="Dictionary",
                option_c="Set",
                option_d="Tuple",
                correct_option="D",
                explanation="Tuples are immutable sequences in Python.",
            ),
        ]
    )

    db.commit()
