import os
import mysql.connector
from dotenv import load_dotenv

# The password lives in a file called .env, which git ignores. See .env.example
load_dotenv()

def resetDatabase(cursor):
    tables = ["students", "subjects", "modules", "studentmodules"]

    cursor.execute("SET FOREIGN_KEY_CHECKS=0")

    for table in tables:
        cursor.execute(f"TRUNCATE TABLE {table}")
        cursor.execute(f"ALTER TABLE {table} AUTO_INCREMENT = 1")

    cursor.execute("SET FOREIGN_KEY_CHECKS=1")

def addStudentData(cursor, db):
    query = """
        INSERT INTO students (studentName, studentGender, studentCode, studentSubjectId)
        VALUES
        ('Alice Peters', 'F', 'ap110', 1),
        ('Bob Chandler', 'M', 'bc42', 2),
        ('Charlie Kirk', 'M', 'ck91', 1),
        ('David Harry', 'M', 'dh100', 3),
        ("Darren Henry", 'M', 'dh99', 3),
        ("Dave Hill", 'M', 'dh1001', 3)"""
    cursor.execute(query)
    db.commit()

def addSubjectData(cursor, db):
    query = """
        INSERT INTO subjects (subjectName, subjectDescription, subjectCode)
        VALUES
        ('Computer Science', 'Computer Science is the study of computers and computational systems.', 'COMPCSI'),
        ('Artificial Intelligence', 'Artificial Intelligence is the study of intelligent agents and systems.', 'COMPAI'),
        ('Algorithms', 'Algorithms are the building blocks of computer science.', 'COMPALG')"""
    cursor.execute(query)
    db.commit()

def addModuleData(cursor, db):
    query = """
        INSERT INTO modules (moduleName, moduleDescription, percentageComponent, moduleCode)
        VALUES
            ('Foundations of Computing 1', 'Mathematics is the study of numbers, shapes, and patterns.', 50, 'COMPFOC1'),
            ('Foundations of Computing 2', 'Computer Science is the study of computers and computational systems.', 50, 'COMPFOC2'),
            ('Data Structures and Algorithms', 'Data Structures and Algorithms are the building blocks of computer science.', 20, 'COMPDSA'),
            ('Introduction to Artificial Intelligence', 'Artificial Intelligence is the study of intelligent agents and systems.', 20, 'COMPAI');
    """
    cursor.execute(query)
    db.commit()


def addStudentModuleData(cursor, db):
    query = """
        INSERT INTO studentmodules (studentId, moduleId, mark)
        VALUES
        (1, 1, 70),
        (1, 2, 80),
        (2, 3, 90),
        (3, 1, 55),
        (3, 2, 65),
        (3, 3, 75),
        (4, 4, 55)
"""
    cursor.execute(query)
    db.commit()

def main():
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ["MYSQL_PASSWORD"],
        database="subjectStudentDB"
    )

    cursor = db.cursor()

    resetDatabase(cursor)

    print("Database reset.")
    print("Adding module data...")
    addModuleData(cursor, db)
    
    print("Adding subject data...")
    addSubjectData(cursor, db)

    print("Adding student data...")
    addStudentData(cursor, db)

    print("Adding student module data...")
    addStudentModuleData(cursor, db)

    cursor.execute("SELECT * FROM modules")
    print("Modules:")
    for module in cursor:
        print(module)

    cursor.execute("SELECT * FROM subjects")
    print("Subjects:")
    for subject in cursor:
        print(subject)

    cursor.execute("SELECT * FROM students")
    print("Students:")
    for student in cursor:
        print(student)

    cursor.execute("SELECT * FROM studentmodules")
    print("Student Modules:")
    for student_module in cursor:
        print(student_module)

if __name__ == "__main__":
    main()
