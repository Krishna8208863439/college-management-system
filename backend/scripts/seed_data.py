"""
Seed script — populates the database with realistic demo data.
Run: python -m scripts.seed_data
"""
import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date, timedelta
import random

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal, engine, Base
from app.core.security import hash_password


DEPARTMENTS = [
    {"code": "CSE", "name": "Computer Science & Engineering"},
    {"code": "ECE", "name": "Electronics & Communication Engineering"},
    {"code": "ME",  "name": "Mechanical Engineering"},
    {"code": "CE",  "name": "Civil Engineering"},
    {"code": "EEE", "name": "Electrical & Electronics Engineering"},
    {"code": "MBA", "name": "Master of Business Administration"},
]

COURSES = [
    {"code": "BTECH-CSE", "name": "B.Tech Computer Science", "dept": "CSE", "sems": 8},
    {"code": "BTECH-ECE", "name": "B.Tech Electronics", "dept": "ECE", "sems": 8},
    {"code": "BTECH-ME",  "name": "B.Tech Mechanical", "dept": "ME",  "sems": 8},
    {"code": "BTECH-CE",  "name": "B.Tech Civil", "dept": "CE",  "sems": 8},
    {"code": "MBA",       "name": "MBA", "dept": "MBA", "sems": 4},
]

SUBJECTS_CSE = [
    ("CS101", "Engineering Mathematics", 1, 4),
    ("CS102", "Programming in C", 1, 4),
    ("CS103", "Digital Electronics", 1, 3),
    ("CS201", "Data Structures", 2, 4),
    ("CS202", "Object Oriented Programming", 2, 4),
    ("CS203", "Discrete Mathematics", 2, 3),
    ("CS301", "Algorithms", 3, 4),
    ("CS302", "Database Management Systems", 3, 4),
    ("CS303", "Operating Systems", 3, 4),
    ("CS401", "Computer Networks", 4, 4),
    ("CS402", "Software Engineering", 4, 3),
    ("CS403", "Machine Learning", 4, 3),
    ("CS501", "Artificial Intelligence", 5, 4),
    ("CS502", "Web Technologies", 5, 3),
    ("CS601", "Cloud Computing", 6, 3),
    ("CS602", "Cyber Security", 6, 3),
    ("CS701", "Deep Learning", 7, 3),
    ("CS801", "Project Work", 8, 6),
]

STUDENT_NAMES = [
    "Aarav Sharma", "Priya Patel", "Rahul Singh", "Sneha Rao", "Kiran Kumar",
    "Arjun Nair", "Meera Iyer", "Rohan Gupta", "Ananya Joshi", "Vikram Das",
    "Kavya Reddy", "Aditya Verma", "Pooja Mehta", "Suresh Pillai", "Divya Kumar",
    "Nikhil Mishra", "Riya Shah", "Abhishek Tiwari", "Lakshmi Venkat", "Harsh Aggarwal",
    "Sowmya Krishnan", "Manish Dubey", "Pallavi Sinha", "Sunil Pandey", "Deepika Nair",
    "Akash Bansal", "Swathi Rao", "Vivek Jain", "Geeta Sharma", "Rajesh Kulkarni",
]

TEACHER_NAMES = [
    ("Dr. Anand Kumar", "Associate Professor", "Ph.D CSE", 12),
    ("Prof. Meena Sharma", "Professor", "Ph.D Mathematics", 18),
    ("Dr. Rajesh Patel", "Assistant Professor", "Ph.D ECE", 8),
    ("Prof. Sunita Rao", "Professor", "Ph.D Management", 22),
    ("Dr. Vijay Singh", "Associate Professor", "Ph.D ME", 15),
    ("Prof. Kavya Iyer", "Assistant Professor", "Ph.D CSE", 5),
    ("Dr. Mohan Das", "Professor", "Ph.D AI/ML", 20),
    ("Prof. Leela Nair", "Associate Professor", "Ph.D ECE", 11),
    ("Dr. Pradeep Joshi", "Assistant Professor", "Ph.D Mathematics", 7),
    ("Prof. Shalini Verma", "Professor", "Ph.D IT", 16),
]


async def seed(db: AsyncSession) -> None:
    print("🌱 Starting database seed...")

    # ── Admin User ────────────────────────────────────────────────────────────
    print("  Creating admin user...")
    await db.execute(text("""
        INSERT INTO users (email, hashed_password, role, is_verified)
        VALUES (:email, :pwd, 'admin', true)
        ON CONFLICT (email) DO NOTHING
    """), {"email": "admin@college.edu", "pwd": hash_password("Admin@123")})

    # ── Academic Year ─────────────────────────────────────────────────────────
    print("  Creating academic year...")
    ay_result = await db.execute(text("""
        INSERT INTO academic_years (year_label, start_date, end_date, is_current)
        VALUES ('2024-25', '2024-07-01', '2025-06-30', true)
        ON CONFLICT DO NOTHING
        RETURNING id
    """))
    ay_row = ay_result.fetchone()
    if not ay_row:
        ay_row = await db.execute(
            text("SELECT id FROM academic_years WHERE year_label = '2024-25'")
        )
        ay_row = ay_row.fetchone()
    ay_id = ay_row[0]

    # ── Departments ───────────────────────────────────────────────────────────
    print("  Creating departments...")
    dept_ids = {}
    for dept in DEPARTMENTS:
        result = await db.execute(text("""
            INSERT INTO departments (code, name) VALUES (:code, :name)
            ON CONFLICT (code) DO UPDATE SET name = EXCLUDED.name
            RETURNING id, code
        """), dept)
        row = result.fetchone()
        if row:
            dept_ids[row[1]] = row[0]

    # ── Courses ───────────────────────────────────────────────────────────────
    print("  Creating courses...")
    course_ids = {}
    for course in COURSES:
        dept_id = dept_ids.get(course["dept"])
        if not dept_id:
            continue
        result = await db.execute(text("""
            INSERT INTO courses (code, name, department_id, total_semesters)
            VALUES (:code, :name, :dept_id, :sems)
            ON CONFLICT (code) DO UPDATE SET name = EXCLUDED.name
            RETURNING id, code
        """), {"code": course["code"], "name": course["name"],
               "dept_id": dept_id, "sems": course["sems"]})
        row = result.fetchone()
        if row:
            course_ids[row[1]] = row[0]

    await db.flush()

    # ── CSE Subjects ──────────────────────────────────────────────────────────
    print("  Creating subjects...")
    cse_course_id = course_ids.get("BTECH-CSE")
    subject_ids = {}
    if cse_course_id:
        for code, name, sem, credits in SUBJECTS_CSE:
            result = await db.execute(text("""
                INSERT INTO subjects (code, name, course_id, semester, credits)
                VALUES (:code, :name, :cid, :sem, :cred)
                ON CONFLICT (code) DO UPDATE SET name = EXCLUDED.name
                RETURNING id, code
            """), {"code": code, "name": name, "cid": cse_course_id,
                   "sem": sem, "cred": credits})
            row = result.fetchone()
            if row:
                subject_ids[row[1]] = row[0]

    await db.flush()

    # ── Batch ─────────────────────────────────────────────────────────────────
    print("  Creating batches...")
    batch_id = None
    if cse_course_id:
        result = await db.execute(text("""
            INSERT INTO batches (name, course_id, academic_year_id, section, current_semester)
            VALUES ('CSE-A 2024', :cid, :ay, 'A', 4)
            ON CONFLICT DO NOTHING
            RETURNING id
        """), {"cid": cse_course_id, "ay": ay_id})
        row = result.fetchone()
        if row:
            batch_id = row[0]
        else:
            row = await db.execute(text(
                "SELECT id FROM batches WHERE name = 'CSE-A 2024'"
            ))
            batch_id = row.fetchone()[0]

    await db.flush()

    # ── Teachers ──────────────────────────────────────────────────────────────
    print("  Creating teachers...")
    teacher_ids = []
    cse_dept_id = dept_ids.get("CSE")
    for i, (name, desig, qual, exp) in enumerate(TEACHER_NAMES):
        email = f"teacher{i+1:02d}@college.edu"
        await db.execute(text("""
            INSERT INTO users (email, hashed_password, role, is_verified)
            VALUES (:email, :pwd, 'teacher', true)
            ON CONFLICT (email) DO NOTHING
        """), {"email": email, "pwd": hash_password("Teacher@123")})

        user_row = await db.execute(
            text("SELECT id FROM users WHERE email = :email"), {"email": email}
        )
        user_id = user_row.fetchone()[0]

        emp_id = f"EMP{101 + i}"
        result = await db.execute(text("""
            INSERT INTO teachers
                (user_id, employee_id, department_id, designation, qualification, experience_years)
            VALUES (:uid, :emp, :dept, :desig, :qual, :exp)
            ON CONFLICT (employee_id) DO NOTHING
            RETURNING id
        """), {"uid": user_id, "emp": emp_id, "dept": cse_dept_id,
               "desig": desig, "qual": qual, "exp": exp})
        row = result.fetchone()
        if row:
            teacher_ids.append(row[0])

    await db.flush()

    # ── Teacher Subject Assignments ───────────────────────────────────────────
    if teacher_ids and subject_ids and batch_id:
        print("  Assigning subjects to teachers...")
        sub_list = list(subject_ids.values())
        for i, sub_id in enumerate(sub_list[:len(teacher_ids)]):
            t_id = teacher_ids[i % len(teacher_ids)]
            await db.execute(text("""
                INSERT INTO teacher_subjects (teacher_id, subject_id, batch_id, academic_year_id)
                VALUES (:tid, :sid, :bid, :ay)
                ON CONFLICT DO NOTHING
            """), {"tid": t_id, "sid": sub_id, "bid": batch_id, "ay": ay_id})

    await db.flush()

    # ── Students ──────────────────────────────────────────────────────────────
    print(f"  Creating {len(STUDENT_NAMES)} students...")
    student_ids = []
    for i, name in enumerate(STUDENT_NAMES):
        email = f"student{i+1:02d}@college.edu"
        await db.execute(text("""
            INSERT INTO users (email, hashed_password, role, is_verified)
            VALUES (:email, :pwd, 'student', true)
            ON CONFLICT (email) DO NOTHING
        """), {"email": email, "pwd": hash_password("Student@123")})

        user_row = await db.execute(
            text("SELECT id FROM users WHERE email = :email"), {"email": email}
        )
        user_id = user_row.fetchone()[0]

        roll = f"CS21{i+1:03d}"
        dob = date(2002, random.randint(1, 12), random.randint(1, 28))
        result = await db.execute(text("""
            INSERT INTO students
                (user_id, roll_number, batch_id, department_id, course_id,
                 current_semester, admission_date, dob, gender, phone,
                 guardian_name, guardian_email, category)
            VALUES
                (:uid, :roll, :bid, :dept, :course, 4,
                 '2021-07-01', :dob, :gender, :phone,
                 :guardian, :gemail, :cat)
            ON CONFLICT (roll_number) DO NOTHING
            RETURNING id
        """), {
            "uid": user_id,
            "roll": roll,
            "bid": batch_id,
            "dept": cse_dept_id,
            "course": cse_course_id,
            "dob": dob,
            "gender": random.choice(["Male", "Female"]),
            "phone": f"9{random.randint(100000000, 999999999)}",
            "guardian": f"Parent of {name.split()[0]}",
            "gemail": f"parent{i+1:02d}@gmail.com",
            "cat": random.choice(["General", "OBC", "SC", "ST", "General", "General"]),
        })
        row = result.fetchone()
        if row:
            student_ids.append(row[0])

    await db.flush()
    print(f"  ✅ Created {len(student_ids)} students")

    # ── Fee Structures ────────────────────────────────────────────────────────
    print("  Creating fee structures...")
    if cse_course_id:
        await db.execute(text("""
            INSERT INTO fee_structures
                (course_id, academic_year_id, tuition_fee, exam_fee, library_fee,
                 hostel_fee, transport_fee, other_fee)
            VALUES (:cid, :ay, 85000, 5000, 2000, 60000, 12000, 3000)
            ON CONFLICT DO NOTHING
        """), {"cid": cse_course_id, "ay": ay_id})

    # ── Fee Invoices ──────────────────────────────────────────────────────────
    print("  Generating fee invoices...")
    for i, sid in enumerate(student_ids[:10]):
        inv_no = f"INV-2024-{i+1:05d}"
        await db.execute(text("""
            INSERT INTO fee_invoices (invoice_number, student_id, amount_due, due_date, status)
            VALUES (:inv, :sid, 167000, '2024-09-30', :status)
            ON CONFLICT (invoice_number) DO NOTHING
        """), {
            "inv": inv_no,
            "sid": sid,
            "status": random.choice(["paid", "paid", "paid", "pending", "overdue"]),
        })

    await db.flush()

    # ── Attendance Sessions + Records ─────────────────────────────────────────
    print("  Creating attendance data...")
    if teacher_ids and batch_id and subject_ids:
        sub_ids = list(subject_ids.values())
        t_id = teacher_ids[0]
        for day_offset in range(30):
            sess_date = date.today() - timedelta(days=day_offset)
            if sess_date.weekday() >= 5:  # Skip weekends
                continue
            sub_id = sub_ids[day_offset % len(sub_ids)]
            result = await db.execute(text("""
                INSERT INTO attendance_sessions
                    (subject_id, teacher_id, batch_id, session_date, session_type,
                     total_present, total_absent)
                VALUES (:sid, :tid, :bid, :date, 'manual', :present, :absent)
                ON CONFLICT DO NOTHING
                RETURNING id
            """), {
                "sid": sub_id,
                "tid": t_id,
                "bid": batch_id,
                "date": sess_date,
                "present": len(student_ids) - random.randint(0, 5),
                "absent": random.randint(0, 5),
            })
            sess_row = result.fetchone()
            if sess_row and student_ids:
                sess_id = sess_row[0]
                for s_id in student_ids:
                    status = "present" if random.random() > 0.15 else random.choice(["absent", "late"])
                    await db.execute(text("""
                        INSERT INTO attendance_records
                            (session_id, student_id, status, marked_by)
                        VALUES (:sess, :stud, :status, 'manual')
                        ON CONFLICT DO NOTHING
                    """), {"sess": sess_id, "stud": s_id, "status": status})

    await db.flush()

    # ── Notices ───────────────────────────────────────────────────────────────
    print("  Creating notices...")
    admin_row = await db.execute(
        text("SELECT id FROM users WHERE role = 'admin' LIMIT 1")
    )
    admin_id = admin_row.fetchone()[0]

    notices = [
        ("📢 Semester 4 Examinations Schedule", "End semester exams for Semester 4 commence from November 15. Detailed schedule attached.", "exam", "all"),
        ("📚 Library Extended Hours", "Library will remain open until 9 PM during exam season.", "general", "student"),
        ("🎓 Placement Drive - TCS", "TCS campus recruitment drive scheduled for October 20. CGPA 7.0+ eligible.", "general", "student"),
        ("⚠️ Fee Payment Reminder", "Last date for fee payment is September 30. Late fee applicable thereafter.", "general", "student"),
        ("🏆 Annual Tech Fest - TechSpark 2024", "Register now for TechSpark 2024. Events: Hackathon, Robotics, Quiz.", "general", "all"),
    ]
    for title, content, category, role in notices:
        await db.execute(text("""
            INSERT INTO notices (title, content, category, target_role, created_by)
            VALUES (:title, :content, :cat, :role, :by)
            ON CONFLICT DO NOTHING
        """), {"title": title, "content": content, "cat": category, "role": role, "by": admin_id})

    # ── Placement Drives ──────────────────────────────────────────────────────
    print("  Creating placement drives...")
    companies = [
        ("TCS", "Software Engineer", 7.5, 6.0, "upcoming"),
        ("Infosys", "Systems Engineer", 6.5, 6.0, "upcoming"),
        ("Amazon", "SDE-1", 24.0, 7.5, "upcoming"),
        ("Wipro", "Project Engineer", 6.5, 5.5, "ongoing"),
        ("Accenture", "Application Developer", 8.0, 6.0, "completed"),
    ]
    for company, role, pkg, cgpa, status in companies:
        await db.execute(text("""
            INSERT INTO placement_drives
                (company_name, job_role, package_lpa, min_cgpa, status, drive_date)
            VALUES (:co, :role, :pkg, :cgpa, :status, :date)
            ON CONFLICT DO NOTHING
        """), {
            "co": company, "role": role, "pkg": pkg, "cgpa": cgpa,
            "status": status,
            "date": date.today() + timedelta(days=random.randint(7, 60)),
        })

    await db.flush()

    # ── Books ─────────────────────────────────────────────────────────────────
    print("  Adding library books...")
    books = [
        ("978-0262033848", "Introduction to Algorithms", "Cormen et al.", "MIT Press", "CS", 5),
        ("978-0134685991", "Effective Java", "Joshua Bloch", "Addison-Wesley", "CS", 3),
        ("978-1491950357", "Python Data Science Handbook", "VanderPlas", "O'Reilly", "CS", 4),
        ("978-0596517748", "JavaScript: The Good Parts", "Douglas Crockford", "O'Reilly", "CS", 3),
        ("978-0321125217", "Domain-Driven Design", "Eric Evans", "Addison-Wesley", "CS", 2),
        ("978-0131103627", "The C Programming Language", "Kernighan & Ritchie", "Prentice Hall", "CS", 6),
    ]
    for isbn, title, author, pub, cat, copies in books:
        await db.execute(text("""
            INSERT INTO books (isbn, title, author, publisher, category, total_copies, available_copies)
            VALUES (:isbn, :title, :author, :pub, :cat, :total, :avail)
            ON CONFLICT (isbn) DO NOTHING
        """), {"isbn": isbn, "title": title, "author": author, "pub": pub,
               "cat": cat, "total": copies, "avail": copies})

    await db.flush()
    await db.commit()

    print("\n✅ Seed complete!")
    print("=" * 50)
    print("  Demo Credentials:")
    print("  Admin:   admin@college.edu   / Admin@123")
    print("  Teacher: teacher01@college.edu / Teacher@123")
    print("  Student: student01@college.edu / Student@123")
    print("=" * 50)


async def main():
    # Create tables first
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    # Seed data
    async with AsyncSessionLocal() as db:
        await seed(db)


if __name__ == "__main__":
    asyncio.run(main())
