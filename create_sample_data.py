import pandas as pd
import random
from pathlib import Path

random.seed(42)

students = [
    ("Saqib Sharif",   "saqibsharif769@gmail.com"),
    ("Bob Smith",       "bob.smith@university.edu"),
    ("Carol Williams",  "carol.williams@university.edu"),
    ("David Brown",     "david.brown@university.edu"),
    ("Emma Davis",      "emma.davis@university.edu"),
    ("Frank Miller",    "frank.miller@university.edu"),
    ("Grace Wilson",    "grace.wilson@university.edu"),
    ("Henry Moore",     "henry.moore@university.edu"),
    ("Isabella Taylor", "isabella.taylor@university.edu"),
    ("James Anderson",  "james.anderson@university.edu"),
]

# (Task Name, Due Date, Description, submission_rate)
subjects_config = {
    "Mathematics": [
        ("Assignment 1: Calculus Problems", "2026-05-10", "Solve differential equations from Chapter 5", 0.90),
        ("Assignment 2: Linear Algebra",    "2026-05-17", "Matrix operations and eigenvectors",         0.70),
        ("Quiz 1 Report",                   "2026-05-24", "Write-up on quiz solutions and methodology", 0.50),
    ],
    "Physics": [
        ("Lab Report 1: Motion", "2026-05-12", "Document your projectile motion experiment",  0.80),
        ("Problem Set 2",        "2026-05-19", "Thermodynamics problems from Chapter 8",       0.60),
        ("Research Paper",       "2026-05-26", "10-page paper on quantum mechanics basics",    0.40),
    ],
    "Computer_Science": [
        ("Project Proposal",   "2026-05-08", "Submit 2-page proposal for final project",       1.00),
        ("Midterm Assignment", "2026-05-16", "Implement sorting algorithms in Python",          0.70),
        ("Final Project",      "2026-06-01", "Full-stack web application with database",        0.30),
    ],
    "Data_Structures": [
        ("Homework 1: Arrays & Lists", "2026-05-09", "Implement linked list operations",             0.90),
        ("Binary Trees Lab",           "2026-05-21", "Build and traverse binary search trees",       0.60),
        ("Algorithm Analysis",         "2026-05-28", "Big-O analysis report for common algorithms",  0.50),
    ],
    "Statistics": [
        ("Data Analysis Project",  "2026-05-14", "Analyze provided dataset using Python",     0.80),
        ("Regression Assignment",  "2026-05-22", "Linear and logistic regression exercises",  0.70),
        ("Final Report",           "2026-05-30", "Comprehensive statistical analysis report", 0.40),
    ],
}

Path("data").mkdir(exist_ok=True)

for subject, tasks in subjects_config.items():
    tasks_df = pd.DataFrame([
        {"Task Name": t[0], "Due Date": t[1], "Description": t[2]}
        for t in tasks
    ])

    records = []
    for task_name, due_date, desc, rate in tasks:
        for name, email in students:
            records.append({
                "Student Name": name,
                "Email":        email,
                "Task":         task_name,
                "Submitted":    "Yes" if random.random() < rate else "No",
            })

    students_df = pd.DataFrame(records)

    with pd.ExcelWriter(f"data/{subject}.xlsx", engine="openpyxl") as w:
        tasks_df.to_excel(w, sheet_name="Tasks", index=False)
        students_df.to_excel(w, sheet_name="Students", index=False)

    print(f"Created  data/{subject}.xlsx")

print("\nDone! Run:  streamlit run app.py")
