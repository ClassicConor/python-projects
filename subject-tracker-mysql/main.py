import os
import re
import mysql.connector.pooling
from dotenv import load_dotenv

# The password lives in a file called .env, which git ignores. See .env.example
load_dotenv()

connectionPool = mysql.connector.pooling.MySQLConnectionPool(
    pool_name="myPool",
    pool_size=5,
    pool_reset_session=True,
    host="localhost",
    user="root",
    password=os.environ["MYSQL_PASSWORD"],
    database="subjectStudentDB"
)

def executeQuery(query, params = None, fetchOne = False, fetchAll = False, commit = False):
    """Returns the rows asked for. With commit, returns whether the change was saved."""
    db = connectionPool.get_connection()
    cursor = db.cursor()
    result = None
    try:
        cursor.execute(query, params)
        if fetchOne:
            result = cursor.fetchone()
        elif fetchAll:
            result = cursor.fetchall()
        elif commit:
            db.commit()
            result = True
    except mysql.connector.Error as error:
        print(error)
        if fetchAll:
            result = []
        elif commit:
            result = False
    cursor.close()
    db.close()
    return result

def showIntroMessage():
    print("Welcome to the program!")
    print("This program will help you keep track of your subjects and modules.")
    print("Let's get started!")

def displayMainMenu():
    print("1. Students")
    print("2. Subjects")
    print("3. Modules")
    print("4. Exit")

def mainMenuChoice(choice):
    match choice:
        case "1":
            studentMenu()
        case "2":
            subjectMenu()
        case "3":
            moduleMenu()
        case "4":
            exitProgram()
        case _:
            print("Invalid choice")

def studentMenu():
    while True:
        print("What would you like to do with students?")
        print("1. Show all students")
        print("2. Add a student")
        print("3. Edit a student")
        print("4. Delete a student")
        choice = input("Enter your choice (q to return): ")
        os.system("cls" if os.name == "nt" else "clear")
        studentMenuChoice(choice)

def studentMenuChoice(choice):
    match choice:
        case "1":
            showStudentsFunction()
        case "2":
            addStudentFunction()
        case "3":
            editStudentFunction()
        case "4":
            deleteStudentFunction()
        case "q":
            main()
        case _:
            print("Invalid choice. Please select another option.")

def showStudentsFunction():
    print("Showing all students...")

    showStudents()

    print("Would you like to go back to the student menu, or the main menu?")
    choice = input("Enter S for student menu, or anything else for main: ")
    if choice.upper() == "S":
        os.system("cls" if os.name == "nt" else "clear")
        studentMenu()
    else:
        main()

def showStudents():

    students = executeQuery(
        query="""SELECT students.studentID, students.studentName, students.studentGender, subjects.subjectName, students.studentCode
                 FROM students
                JOIN subjects ON students.studentSubjectId = subjects.subjectId
                ORDER BY students.studentCode""",
                fetchAll=True)

    for student in students:
        print(f"ID: {student[0]} Name: {student[1]}    Gender: {student[2]}     Subject: {student[3]}    Student ID: {student[4]}" )

def addStudentFunction():
    print("Adding a student...")
    print("This is the current list of students:")
    showStudents()
    print("Please provide:")
    studentName = checkStudentName()
    studentGender = checkStudentGender()
    studentSubjectId = checkStudentSubjectId()
    studentCode = getstudentCode(studentName)

    query = """INSERT INTO students (studentName, studentGender, studentCode, studentSubjectId) VALUES (%s, %s, %s, %s)"""
    params = (studentName, studentGender, studentCode, studentSubjectId)

    saved = executeQuery(query=query, params=params, commit=True)

    print("Student added successfully." if saved else "That wasn't saved.")
    print("List of current students:")
    showStudents()

    print("Would you like to add another student?")
    choice = input("Enter Y or N: ")
    if choice.upper() == "Y":
        addStudentFunction()
    else:
        studentMenu()

def checkStudentName():
    studentName = input("Please provide the student name: ").title().strip()
    splitName = studentName.split()
    studentNameNoSpaces = "".join(studentName.split())
    if len(splitName) >= 2 and studentNameNoSpaces.isalpha():
        return " ".join(studentName.split())
    # Check for letters and symbols
    elif len(splitName) < 2:
        print("Please provide a first and last name.")
    elif not studentName.isalpha():
        print("Please just use letters.")
    else:
        print("Please provide a valid name.")
    return checkStudentName()
    
def checkStudentGender():
    while True:
        studentGender = input("Please select M, F, or O: ")
        if studentGender.upper() in ["M", "F", "O"]:
            return studentGender
        else:
            print("Please select a valid gender.")

def checkStudentSubjectId():

    print("What subject are they studying?")
    print("Here are the available subjects:")

    subjects = executeQuery(query="SELECT * FROM subjects", fetchAll=True)

    for subject in subjects:
        print(f"{subject[0]}. {subject[1]}")

    subjectIds = [str(subject[0]) for subject in subjects]

    while True:
        studentSubjectId = input("Which subject would you like to add (number): ")
        if studentSubjectId in subjectIds:
            print("Valid subject ID")
            return studentSubjectId
        else:
            print("Please select a valid subject ID.")

def getstudentCode(studentName):

    query = "SELECT studentCode FROM students WHERE LEFT(studentCode, 2) = %s"
    params = (studentName.split()[0][0] + studentName.split()[-1][0],)
    studentCodeInitialsInDB = executeQuery(query=query, params=params, fetchAll=True)

    studentCodeInitials = (studentName.split()[0][0] + studentName.split()[-1][0]).lower()

    studentCodeFirstTwoCharacters = [studentCode[0][:2] for studentCode in studentCodeInitialsInDB]
    if studentCodeInitials not in studentCodeFirstTwoCharacters:
        return studentCodeInitials + "001"
    else:
        print("Unique student ID initials already exist in the database.")
        sortedstudentCodes = max([int(studentCode[0][2:]) for studentCode in studentCodeInitialsInDB])
        return studentCodeInitials + str(sortedstudentCodes + 1).zfill(3)
    
def editStudentFunction():
    showStudents()
    print("Editing a student...")
    print("Which student would you like to edit?")

    while True:
        studentID = input("Please provide the student ID to edit (press q to return): ")

        if studentID == "q":
            os.system("cls" if os.name == "nt" else "clear")
            studentMenu()
        elif checkStudentExists(studentID):
            editStudentDetails(studentID)
        else:
            print("Student does not exist. Please provide a valid student ID.")

def editStudentDetails(studentCode):
    os.system("cls" if os.name == "nt" else "clear")
    query = """
        SELECT students.studentName, students.studentGender, subjects.subjectName, studentCode
        FROM students
        JOIN subjects ON students.studentSubjectId = subjects.subjectId
        WHERE studentCode = %s"""

    while True:
        studentDetails = executeQuery(query=query, params=(studentCode,), fetchOne=True)

        print("Here are the details of the student:")

        print(f"Name: {studentDetails[0]}")
        print(f"Gender: {studentDetails[1]}")
        print(f"Subject: {studentDetails[2]}")
        print(f"Student ID: {studentDetails[3]}")

        print("These are what can be edited:")
        print("- (1) Name")
        print("- (2) Gender")
        print("- (3) Subject")
        print("- (4) Student Code")
        print("- (q) Press q to return to the student menu.")
        choice = input("What would you like to edit: ")
        if choice == "1":
            # A new name or code changes how the student is looked up
            studentCode = editStudentName(studentCode, studentDetails[0])
        elif choice == "2":
            editStudentGender(studentCode, studentDetails[1])
        elif choice == "3":
            editStudentSubject(studentCode, studentDetails[2])
        elif choice == "4":
            studentCode = editStudentCode(studentCode)
        elif choice.upper() == "Q":
            os.system("cls" if os.name == "nt" else "clear")
            studentMenu()
        else:
            os.system("cls" if os.name == "nt" else "clear")
            print("Invalid choice. Please select another option.")

def editStudentName(studentID, currentName):
    print("Editing student name...")
    print(f"Current name: {currentName}")
    newStudentName = checkStudentName()
    newStudentID = getstudentCode(newStudentName)
    query = "UPDATE students SET studentName = %s, studentCode = %s WHERE studentCode = %s"
    params = (newStudentName, newStudentID, studentID, )
    saved = executeQuery(query=query, params=params, commit=True)

    os.system("cls" if os.name == "nt" else "clear")

    print("Student name updated successfully." if saved else "That wasn't saved.")
    showStudents()
    return newStudentID if saved else studentID

def editStudentGender(studentID, currentGender):
    print("Editing student gender...")
    print(f"Current gender: {currentGender}")
    newStudentGender = checkStudentGender()
    query = "UPDATE students SET studentGender = %s WHERE studentCode = %s"
    params = (newStudentGender, studentID,)
    saved = executeQuery(query=query, params=params, commit=True)

    os.system("cls" if os.name == "nt" else "clear")

    print("Student gender updated successfully." if saved else "That wasn't saved.")
    showStudents()

def editStudentSubject(studentID, currentSubject):
    print("Editing student subject...")
    print(f"Current subject: {currentSubject}")
    newStudentSubject = checkStudentSubjectId()
    query = "UPDATE students SET studentSubjectId = %s WHERE studentCode = %s"
    params = (newStudentSubject, studentID,)
    saved = executeQuery(query=query, params=params, commit=True)

    os.system("cls" if os.name == "nt" else "clear")

    print("Student subject updated successfully." if saved else "That wasn't saved.")
    showStudents()

def checkStudentCode():
    while True:
        newCode = input("Please provide the new student code: ").strip().lower()
        # Codes for new students are worked out from the numbers in the existing ones
        if not re.fullmatch("[a-z]{2}[0-9]+", newCode):
            print("Please provide two letters followed by numbers, such as ab001.")
        elif checkStudentExists(newCode):
            print("Student code already exists. Please provide another code.")
        else:
            return newCode

def editStudentCode(studentCode):
    print("Your current student code is: ", studentCode)
    print("What would you like to change it to?")

    newCode = checkStudentCode()

    query = "UPDATE students SET studentCode = %s WHERE studentCode = %s"
    params = (newCode, studentCode,)
    saved = executeQuery(query=query, params=params, commit=True)

    os.system("cls" if os.name == "nt" else "clear")
    print("Student code updated successfully." if saved else "That wasn't saved.")
    showStudents()
    return newCode if saved else studentCode

def deleteStudentFunction():
    print("Deleting a student...")
    print("Which student would you like to provide:")
    print("Here are the current students:")
    showStudents()

    while True:
        studentName = input("Please provide the student ID to delete (press q to return): ")
        if studentName == "q":
            os.system("cls" if os.name == "nt" else "clear")
            studentMenu()
        elif checkStudentExists(studentName):
            saved = executeQuery(query="DELETE FROM students WHERE studentCode = %s", params=(studentName,), commit=True)
            os.system("cls" if os.name == "nt" else "clear")
            print("Student deleted successfully." if saved else "That wasn't deleted.")
            print("This is the updated list of students:")
            showStudents()
        else:
            print("Student does not exist. Please provide a valid student ID.")

def checkStudentExists(studentName):
    student = executeQuery(query="SELECT * FROM students WHERE studentCode = %s", params=(studentName,), fetchOne=True)
    if student:
        return True
    else:
        return False
    
def subjectMenu():
    while True:
        print("What would you like to do with subjects?")
        print("1. Show all subjects")
        print("2. Add a subject")
        print("3. Edit a subject")
        print("4. Delete a subject")
        choice = input("Enter your choice (q to return): ")
        os.system("cls" if os.name == "nt" else "clear")
        subjectMenuChoice(choice)

def subjectMenuChoice(choice):
    match choice:
        case "1":
            showSubjectsFunction()
        case "2":
            addSubjectFunction()
        case "3":
            editSubjectFunction()
        case "4":
            deleteSubjectFunction()
        case "q":
            main()
        case _:
            print("Invalid choice. Please select another option.")

def showSubjectsFunction():
    print("Showing all subjects...")

    showSubjects()

    print("Would you like to go back to the subject menu, or the main menu?")
    choice = input("Enter S for subject menu, or anything else for main: ")
    if choice.upper() == "S":
        os.system("cls" if os.name == "nt" else "clear")
        subjectMenu()
    else:
        main()

def showSubjects():
    subjects = executeQuery(query="SELECT * FROM subjects", fetchAll=True)

    for subject in subjects:
        print(f"Subject: {subject[1]} Description: {subject[2]}  Code: {subject[3]}")

def addSubjectFunction():
    os.system("cls" if os.name == "nt" else "clear")
    print("Adding a subject...")
    print("This is the current list of subjects:")
    showSubjects()
    print("Please provide:")
    subjectName = checkSubjectName()
    subjectDescription = checkSubjectDescription()
    subjectCode = getSubjectCode()

    print(f"subject Code: {subjectCode}")

    query = "INSERT INTO subjects (subjectName, subjectDescription, subjectCode) VALUES (%s, %s, %s)"
    params = (subjectName, subjectDescription, subjectCode,)

    saved = executeQuery(query=query, params=params, commit=True)

    print("Subject added successfully." if saved else "That wasn't saved.")
    print("List of current subjects:")
    showSubjects()

    print("Would you like to add another subject?")
    choice = input("Enter Y or N: ")
    if choice.upper() == "Y":
        addSubjectFunction()
    else:
        subjectMenu()

def checkSubjectName():
    subjectName = input("Please provide the subject name: ").title().strip()
    if len(subjectName.split()) >= 1:
        return subjectName
    else:
        print("Please provide a valid name.")
    return checkSubjectName()

def checkSubjectDescription():
    subjectDescription = input("Please provide the subject description: ").strip()
    if len(subjectDescription) > 0 and len (subjectDescription) <= 255:
        return subjectDescription
    elif len(subjectDescription) > 255:
        print("Description is too long. Please provide a description less than 255 characters.")
    elif len(subjectDescription) == 0:
        print("Please provide a description.")
    else:
        print("Please provide a valid description.")
    return checkSubjectDescription()

def getSubjectCode():
    query = "SELECT subjectCode FROM subjects"
    subjectCodeInitialsInDB = executeQuery(query=query, fetchAll=True)
    currentSubjectsCodesInDB = [subject[0] for subject in subjectCodeInitialsInDB]

    subjectCode = input("Please provide the subject code: ").strip().upper().replace(" ", "")

    if subjectCode in currentSubjectsCodesInDB:
        print("Subject code already exists. Please provide another code.")
    elif len(subjectCode) > 10:
        print("Subject code is too long. Please provide a code less than 10 characters.")
    elif not subjectCode.isalnum():
        print("Subject code contains invalid characters. Please provide a code with only alphanumeric characters.")
    else:
        print("Valid subject code: ", subjectCode)
        return subjectCode
    return getSubjectCode()

def editSubjectFunction():
    showSubjects()
    print("Editing a subject...")
    print("Which subject would you like to edit?")

    while True:
        subjectCode = input("Please provide the subject Code to edit (press q to return): ")

        if subjectCode == "q":
            os.system("cls" if os.name == "nt" else "clear")
            subjectMenu()
        elif checkSubjectExists(subjectCode):
            editSubjectDetails(subjectCode)
        else:
            print("Subject does not exist. Please provide a valid subject ID.")

def checkSubjectExists(subjectCode):
    subject = executeQuery(query="SELECT * FROM subjects WHERE subjectCode = %s", params=(subjectCode,), fetchOne=True)
    if subject:
        return True
    else:
        return False

def editSubjectDetails(subjectCode):
    os.system("cls" if os.name == "nt" else "clear")
    query = "SELECT * FROM subjects WHERE subjectCode = %s"

    while True:
        subjectDetails = executeQuery(query=query, params=(subjectCode,), fetchOne=True)

        print("Here are the details of the subject:")

        print(f"Name: {subjectDetails[1]}")
        print(f"Description: {subjectDetails[2]}")

        print("These are what can be edited:")
        print("- (1) Name")
        print("- (2) Description")
        print("- (q) Press q to return to the subject menu.")
        choice = input("What would you like to edit: ")
        if choice == "1":
            editSubjectName(subjectCode, subjectDetails[1])
        elif choice == "2":
            editSubjectDescription(subjectCode, subjectDetails[2])
        elif choice.upper() == "Q":
            os.system("cls" if os.name == "nt" else "clear")
            subjectMenu()
        else:
            print("Invalid choice. Please select another option.")

def editSubjectName(subjectCode, currentName):
    print("Editing subject name...")
    print(f"Current name: {currentName}")
    newSubjectName = checkSubjectName()
    query = "UPDATE subjects SET subjectName = %s WHERE subjectCode = %s"
    params = (newSubjectName, subjectCode, )
    saved = executeQuery(query=query, params=params, commit=True)

    print("Subject name updated successfully." if saved else "That wasn't saved.")
    showSubjects()

def editSubjectDescription(subjectCode, currentDescription):
    print("Editing subject description...")
    print(f"Current description: {currentDescription}")
    newSubjectDescription = checkSubjectDescription()
    query = "UPDATE subjects SET subjectDescription = %s WHERE subjectCode = %s"
    params = (newSubjectDescription, subjectCode,)
    saved = executeQuery(query=query, params=params, commit=True)

    print("Subject description updated successfully." if saved else "That wasn't saved.")
    showSubjects()

def deleteSubjectFunction():
    print("Deleting a subject...")
    print("Which subject would you like to provide:")
    print("Here are the current subjects:")
    showSubjects()

    while True:
        subjectCode = input("Please provide the subject code to delete (press q to return): ")
        if subjectCode == "q":
            os.system("cls" if os.name == "nt" else "clear")
            subjectMenu()
        elif checkSubjectExists(subjectCode):
            saved = executeQuery(query="DELETE FROM subjects WHERE subjectCode = %s", params=(subjectCode,), commit=True)
            print("Subject deleted successfully." if saved else "That wasn't deleted.")
            print("This is the updated list of subjects:")
            showSubjects()
        else:
            print("Subject does not exist. Please provide a valid subject ID.")

def moduleMenu():
    while True:
        print("What would you like to do with modules?")
        print("1. Show all modules")
        print("2. Add a module")
        print("3. Edit a module")
        print("4. Delete a module")
        choice = input("Enter your choice (q to return): ")
        os.system("cls" if os.name == "nt" else "clear")
        moduleMenuChoice(choice)

def moduleMenuChoice(choice):
    match choice:
        case "1":
            showModulesFunction()
        case "2":
            addModuleFunction()
        case "3":
            editModuleFunction()
        case "4":
            deleteModuleFunction()
        case "q":
            main()
        case _:
            print("Invalid choice. Please select another option.")

def showModulesFunction():
    print("Showing all modules...")

    showModules()

    print("Would you like to go back to the module menu, or the main menu?")
    choice = input("Enter M for module menu, or anything else for main: ")
    if choice.upper() == "M":
        os.system("cls" if os.name == "nt" else "clear")
        moduleMenu()
    else:
        main()

def showModules():
    modules = executeQuery(query="SELECT * FROM modules", fetchAll=True)

    for module in modules:
        print(f"Module: {module[1]} Description: {module[2]} Percentage Component: {module[3]} Module Code: {module[4]}")

def addModuleFunction():
    os.system("cls" if os.name == "nt" else "clear")
    print("Adding a module...")
    print("This is the current list of modules:")
    showModules()
    print("Please provide:")
    moduleName = checkModuleName()
    moduleDescription = checkModuleDescription()
    modulePercentageComponent = checkModulePercentageComponent()
    moduleCode = checkModuleCode()

    query = "INSERT INTO modules (moduleName, moduleDescription, percentageComponent, moduleCode) VALUES (%s, %s, %s, %s)"
    params = (moduleName, moduleDescription, modulePercentageComponent, moduleCode,)

    saved = executeQuery(query=query, params=params, commit=True)

    print("Module added successfully." if saved else "That wasn't saved.")
    print("List of current modules:")
    showModules()

    print("Would you like to add another module?")
    choice = input("Enter Y or N: ")
    if choice.upper() == "Y":
        addModuleFunction()
    else:
        moduleMenu()

def checkModuleName():
    moduleName = input("Please provide the module name: ").title().strip()
    if len(moduleName.split()) >= 1:
        return moduleName
    else:
        print("Please provide a valid name.")
    return checkModuleName()

def checkModuleDescription():
    moduleDescription = input("Please provide the module description: ").strip()
    if len(moduleDescription) > 0 and len (moduleDescription) <= 255:
        return moduleDescription
    elif len(moduleDescription) > 255:
        print("Description is too long. Please provide a description less than 255 characters.")
    elif len(moduleDescription) == 0:
        print("Please provide a description.")
    else:
        print("Please provide a valid description.")
    return checkModuleDescription()

def checkModulePercentageComponent():
    while True:
        modulePercentageComponent = input("Please provide the module percentage component: ")
        if modulePercentageComponent.isdigit() and int(modulePercentageComponent) >= 0 and int(modulePercentageComponent) <= 100:
            return modulePercentageComponent
        else:
            print("Please provide a valid percentage component.")

def checkModuleCode():
    query = "SELECT moduleCode FROM modules"
    moduleCodeInitialsInDB = executeQuery(query=query, fetchAll=True)
    currentModulesCodesInDB = [module[0] for module in moduleCodeInitialsInDB]

    moduleCode = input("Please provide the module code: ").strip().upper().replace(" ", "")

    if moduleCode in currentModulesCodesInDB:
        print("Module code already exists. Please provide another code.")
    elif len(moduleCode) > 10:
        print("Module code is too long. Please provide a code less than 10 characters.")
    elif not moduleCode.isalnum():
        print("Module code contains invalid characters. Please provide a code with only alphanumeric characters.")
    else:
        print("Valid module code: ", moduleCode)
        return moduleCode
    return checkModuleCode()

def editModuleFunction():
    showModules()
    print("Editing a module...")
    print("Which module would you like to edit?")

    while True:
        moduleCode = input("Please provide the module Code to edit (press q to return): ")

        if moduleCode == "q":
            os.system("cls" if os.name == "nt" else "clear")
            moduleMenu()
        elif checkModuleExists(moduleCode):
            editModuleDetails(moduleCode)
        else:
            print("Module does not exist. Please provide a valid module ID.")

def checkModuleExists(moduleCode):
    module = executeQuery(query="SELECT * FROM modules WHERE moduleCode = %s", params=(moduleCode,), fetchOne=True)
    if module:
        return True
    else:
        return False
    
def editModuleDetails(moduleCode):
    os.system("cls" if os.name == "nt" else "clear")
    query = "SELECT * FROM modules WHERE moduleCode = %s"

    while True:
        moduleDetails = executeQuery(query=query, params=(moduleCode,), fetchOne=True)

        print("Here are the details of the module:")
        print(f"Name: {moduleDetails[1]}")
        print(f"Description: {moduleDetails[2]}")
        print(f"Percentage Component: {moduleDetails[3]}")
        print(f"Module Code: {moduleDetails[4]}")

        print("These are what can be edited:")
        print("- (1) Name")
        print("- (2) Description")
        print("- (3) Percentage Component")
        print("- (4) Module Code")
        print("- (q) Press q to return to the module menu.")
        choice = input("What would you like to edit: ")
        if choice == "1":
            editModuleName(moduleCode, moduleDetails[1])
        elif choice == "2":
            editModuleDescription(moduleCode, moduleDetails[2])
        elif choice == "3":
            editModulePercentageComponent(moduleCode, moduleDetails[3])
        elif choice == "4":
            moduleCode = editModuleCode(moduleCode)
        elif choice.upper() == "Q":
            os.system("cls" if os.name == "nt" else "clear")
            moduleMenu()
        else:
            print("Invalid choice. Please select another option.")

def editModuleName(moduleCode, currentName):
    print("Editing module name...")
    print(f"Current name: {currentName}")
    newModuleName = checkModuleName()
    query = "UPDATE modules SET moduleName = %s WHERE moduleCode = %s"
    params = (newModuleName, moduleCode, )
    saved = executeQuery(query=query, params=params, commit=True)

    print("Module name updated successfully." if saved else "That wasn't saved.")
    showModules()

def editModuleDescription(moduleCode, currentDescription):
    print("Editing module description...")
    print(f"Current description: {currentDescription}")
    newModuleDescription = checkModuleDescription()
    query = "UPDATE modules SET moduleDescription = %s WHERE moduleCode = %s"
    params = (newModuleDescription, moduleCode,)
    saved = executeQuery(query=query, params=params, commit=True)

    print("Module description updated successfully." if saved else "That wasn't saved.")
    showModules()

def editModulePercentageComponent(moduleCode, currentPercentageComponent):
    print("Editing module percentage component...")
    print(f"Current percentage component: {currentPercentageComponent}")
    newModulePercentageComponent = checkModulePercentageComponent()
    query = "UPDATE modules SET percentageComponent = %s WHERE moduleCode = %s"
    params = (newModulePercentageComponent, moduleCode,)
    saved = executeQuery(query=query, params=params, commit=True)

    print("Module percentage component updated successfully." if saved else "That wasn't saved.")
    showModules()

def editModuleCode(moduleCode):
    print("Your current module code is: ", moduleCode)
    print("What would you like to change it to?")

    newCode = checkModuleCode()

    query = "UPDATE modules SET moduleCode = %s WHERE moduleCode = %s"
    params = (newCode, moduleCode,)
    saved = executeQuery(query=query, params=params, commit=True)

    print("Module code updated successfully." if saved else "That wasn't saved.")
    showModules()
    return newCode if saved else moduleCode

def deleteModuleFunction():
    print("Deleting a module...")
    print("Which module would you like to provide:")
    print("Here are the current modules:")
    showModules()

    while True:
        moduleCode = input("Please provide the module code to delete (press q to return): ").upper()
        if moduleCode == "Q":
            os.system("cls" if os.name == "nt" else "clear")
            moduleMenu()
        elif checkModuleExists(moduleCode):
            saved = executeQuery(query="DELETE FROM modules WHERE moduleCode = %s", params=(moduleCode,), commit=True)
            print("Module deleted successfully." if saved else "That wasn't deleted.")
            print("This is the updated list of modules:")
            showModules()
        else:
            print("Module does not exist. Please provide a valid module ID.")

def exitProgram():
    print("Exiting program")
    exit()

def main():
    os.system("cls" if os.name == "nt" else "clear")
    showIntroMessage()

    while True:
        displayMainMenu()
        choice = input("Enter your choice: ")
        os.system("cls" if os.name == "nt" else "clear")

        mainMenuChoice(choice)

if __name__ == "__main__":
    main()
