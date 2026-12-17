import os
import mysql.connector
from dotenv import load_dotenv

# The password lives in a file called .env, which git ignores. See .env.example
load_dotenv()

def drop_database(cursor):
    query = "DROP DATABASE IF EXISTS subjectStudentDB"
    cursor.execute(query)

def create_database(cursor):
    query = "CREATE DATABASE IF NOT EXISTS subjectStudentDB"
    cursor.execute(query)

def create_students_table(cursor):
    query = """
        CREATE TABLE IF NOT EXISTS students (
            studentId INT AUTO_INCREMENT PRIMARY KEY,
            studentName VARCHAR(255) NOT NULL,
            studentGender ENUM('M', 'F', 'O') NOT NULL,
            studentCode VARCHAR(255) NOT NULL,
            studentSubjectId INT NOT NULL,
            FOREIGN KEY (studentSubjectId) REFERENCES subjects(subjectId) ON DELETE CASCADE
        )
    """
    cursor.execute(query)

def create_subjects_table(cursor):
    query = """
        CREATE TABLE IF NOT EXISTS subjects (
            subjectId INT AUTO_INCREMENT PRIMARY KEY,
            subjectName VARCHAR(255) NOT NULL,
            subjectDescription VARCHAR(255) NOT NULL,
            subjectCode VARCHAR(10) NOT NULL
        )
    """
    cursor.execute(query)

def create_modules_table(cursor):
    query = """
        CREATE TABLE IF NOT EXISTS modules (
            moduleId INT AUTO_INCREMENT PRIMARY KEY,
            moduleName VARCHAR(255) NOT NULL,
            moduleDescription VARCHAR(255) NOT NULL,
            percentageComponent INT NOT NULL,
            moduleCode VARCHAR(10) NOT NULL
        )
    """
    cursor.execute(query)

def create_student_modules_table(cursor):
    query = """
        CREATE TABLE IF NOT EXISTS studentmodules (
            studentModuleId INT AUTO_INCREMENT PRIMARY KEY,
            studentId INT NOT NULL,
            moduleId INT NOT NULL,
            mark INT NOT NULL,
            FOREIGN KEY (studentId) REFERENCES students(studentId) ON DELETE CASCADE,
            FOREIGN KEY (moduleId) REFERENCES modules(moduleId) ON DELETE CASCADE
            )
"""
    cursor.execute(query)

def main():
    db = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.environ["MYSQL_PASSWORD"]
    )
    cursor = db.cursor()

    # Drop the database if it exists
    drop_database(cursor)

    create_database(cursor)

    # Switch to the new database
    cursor.execute("USE subjectStudentDB")

    create_subjects_table(cursor)
    create_modules_table(cursor)
    create_students_table(cursor)
    
    create_student_modules_table(cursor)

    cursor.execute("SHOW TABLES")
    for table in cursor:
        print(table)

if __name__ == "__main__":
    main()
