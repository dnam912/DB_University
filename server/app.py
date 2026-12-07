from flask import Flask, render_template, session, request
import pymysql
from db.config import configure
from db.connection import get_db_connection
from api import auth    # Initialize signup / login / logout
from api import proc_admin, proc_additionalQueries



# ===== ===== ===== ===== =====
# CONFIGURATION
# ===== ===== ===== ===== =====

# The compiler cannot find a directory of server/templates/index.html
# without using template_folder="static".
app = Flask(__name__, static_folder="static", template_folder="static")
configure(app)
auth.init_auth(app)

app.add_url_rule("/signup/", view_func=auth.signup, methods=["GET", "POST"])
app.add_url_rule("/login/", view_func=auth.login, methods=["GET", "POST"])
app.add_url_rule("/logout/", view_func=auth.logout)

@app.route("/")
def index():
    return render_template(
        "index.html",
        name=session.get("name"),
        username=session.get("username"),)



# ===== ===== ===== ===== =====
# ENDPOINTS FOR ADMIN
# ===== ===== ===== ===== =====

# Admin
@app.route("/admin")
def admin():
    return render_template("admin/admin.html")

# CRUD Instructor
@app.route("/admin/instructors")
def admin_read_all_instructors():
    return proc_admin.read_all_instructors()

@app.route("/admin/instructors/create", methods=["POST"])
def admin_create_instructor():
    return proc_admin.create_instructor()

@app.route("/admin/instructors/<instructor_id>")
def admin_read_instructor(instructor_id):
    return proc_admin.read_instructor(instructor_id)

@app.route("/admin/instructors/update", methods=["GET", "POST"])
def admin_update_instructor():
    return proc_admin.update_instructor()

@app.route("/admin/instructors/delete", methods=["GET", "POST"])
def admin_delete_instructor():
    return proc_admin.delete_instructor()


# CRUD Student
@app.route("/admin/students")
def admin_read_all_students():
    return proc_admin.read_all_students()

@app.route("/admin/students/create", methods=["POST"])
def admin_create_student():
    return proc_admin.create_student()

@app.route("/admin/students/<student_id>")
def admin_read_student(student_id):
    return proc_admin.read_student(student_id)

@app.route("/admin/students/update", methods=["GET", "POST"])
def admin_update_student():
    return proc_admin.update_student()

@app.route("/admin/students/delete", methods=["GET", "POST"])
def admin_delete_student():
    return proc_admin.delete_student()


# CRUD Course
@app.route("/admin/courses")
def admin_read_all_courses():
    return proc_admin.read_all_courses()

@app.route("/admin/courses/create", methods=["POST"])
def admin_create_course():
    return proc_admin.create_course()

@app.route("/admin/courses/<course_id>")
def admin_read_course(course_id):
    return proc_admin.read_course(course_id)

@app.route("/admin/courses/update", methods=["GET", "POST"])
def admin_update_course():
    return proc_admin.update_course()

@app.route("/admin/courses/delete", methods=["GET", "POST"])
def admin_delete_course():
    return proc_admin.delete_course()


# CRUD Department
@app.route("/admin/departments")
def admin_read_all_departments():
    return proc_admin.read_all_departments()

@app.route("/admin/departments/create", methods=["POST"])
def admin_create_department():
    return proc_admin.create_department()

@app.route("/admin/departments/<dept_id>")
def admin_read_department(dept_id):
    return proc_admin.read_department(dept_id)

@app.route("/admin/departments/update", methods=["GET", "POST"])
def admin_update_department():
    return proc_admin.update_department()

@app.route("/admin/departments/delete", methods=["GET", "POST"])
def admin_delete_department():
    return proc_admin.delete_department()


# CRUD Classroom
@app.route("/admin/classrooms")
def admin_read_all_classrooms():
    return proc_admin.read_all_classrooms()

@app.route("/admin/classrooms/create", methods=["POST"])
def admin_create_classroom():
    return proc_admin.create_classroom()

@app.route("/admin/classrooms/<building>/<room_number>")
def admin_read_classroom(building, room_number):
    return proc_admin.read_classroom(building, room_number)

@app.route("/admin/classrooms/update", methods=["GET", "POST"])
def admin_update_classroom():
    return proc_admin.update_classroom()

@app.route("/admin/classrooms/delete", methods=["GET", "POST"])
def admin_delete_classroom():
    return proc_admin.delete_classroom()


# CRUD Section
@app.route("/admin/sections")
def admin_read_all_sections():
    return proc_admin.read_all_sections()

@app.route("/admin/sections/create", methods=["POST"])
def admin_create_section():
    return proc_admin.create_section()

@app.route("/admin/sections/<course_id>/<sec_number>/<semester>/<int:year>")
def admin_read_section(course_id, sec_number, semester, year):
    return proc_admin.read_section(course_id, sec_number, semester, year)

@app.route("/admin/sections/update", methods=["GET", "POST"])
def admin_update_section():
    return proc_admin.update_section()

@app.route("/admin/sections/delete", methods=["GET", "POST"])
def admin_delete_section():
    return proc_admin.delete_section()


# CRUD Timeslot
@app.route("/admin/time_slots")
def admin_read_all_time_slots():
    return proc_admin.read_all_time_slots()

@app.route("/admin/time_slots/create", methods=["POST"])
def admin_create_time_slot():
    return proc_admin.create_time_slot()

@app.route("/admin/time_slots/<time_slot_id>")
def admin_read_time_slot(time_slot_id):
    return proc_admin.read_time_slot(time_slot_id)

@app.route("/admin/time_slots/update", methods=["GET", "POST"])
def admin_update_time_slot():
    return proc_admin.update_time_slot()

@app.route("/admin/time_slots/delete", methods=["GET", "POST"])
def admin_delete_time_slot():
    return proc_admin.delete_time_slot()


# Teaches - Instructor to Section
@app.route("/admin/instructorToSection")
def admin_instructor_to_section():
    # return render_template("admin/instructorToSection.html")
    return proc_admin.read_all_instructorToSection()

@app.route("/admin/instructorToSection/assign", methods=["POST"])
def admin_assign_instructor_to_section():
    return proc_admin.assign_instructorToSection()

@app.route("/admin/instructorToSection/modify", methods=["GET", "POST"])
def admin_modify_instructor_to_section():
    return proc_admin.modify_instructorToSection()

@app.route("/admin/instructorToSection/remove", methods=["GET", "POST"])
def admin_remove_instructor_to_section():
    return proc_admin.remove_instructorToSection()


# Admin - Modify Personal Info
@app.route("/admin/modifyPersonalInfo", methods=["GET", "POST"])
def admin_modify_personal_information():
    return proc_admin.modifyPersonalInformation()


# Additional Queries
@app.route("/admin/additionalQueries/aveGrade_students_department", methods=["GET", "POST"])
def admin_give_avg_grade_by_dept():
    return proc_additionalQueries.give_avgGrade_students_by_dept()

@app.route("/admin/additionalQueries/aveGrade_class_semesters", methods=["GET", "POST"])
def admin_give_avg_grade_class_semesters():
    return proc_additionalQueries.give_avgGrade_class_semesters()

@app.route("/admin/additionalQueries/best_worst_classes_semester", methods=["GET", "POST"])
def admin_show_best_worst_classes_semester():
    return proc_additionalQueries.show_best_worst_classes_semester()

@app.route("/admin/additionalQueries/totalNum_students_department", methods=["GET", "POST"])
def admin_show_total_students_by_dept():
    return proc_additionalQueries.show_total_students_by_dept()

@app.route("/admin/additionalQueries/totalNum_students_currentlyEnrolled", methods=["GET", "POST"])
def admin_show_current_students_by_dept():
    return proc_additionalQueries.show_current_students_by_dept()



# ===== ===== ===== ===== =====
# ENDPOINTS FOR INSTRUCTOR
# ===== ===== ===== ===== =====

# Instructor
@app.route("/instructor")
def instructor():
    return render_template("instructor/instructor.html")

@app.route("/instructor/submitGrades")
def submit_grades():
    return render_template("instructor/submitGrades.html")

@app.route("/instructor/submitGradesRoster")
def submit_grades_roster():
    courseid = request.args.get("courseid")
    sec_num = request.args.get("sec_number")
    semester = request.args.get("semester")
    year = request.args.get("year")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    roster = []

    cursor.execute("select instructor_id from instructor where user_id = %s", (session["user_id"]))
    instructor = cursor.fetchone()
    cursor.execute("select * from teaches where teaches_id = %s and course_id = %s and sec_number = %s and semester = %s and year = %s", (instructor["instructor_id"], courseid, sec_num, semester, year))
    teaches = cursor.fetchone()
    if teaches is None:
        cursor.close()
        conn.close()
        return render_template("instructor/submitGrades.html", error="You are not teaching this section.")

    try:
        cursor.callproc("instructor_check_section_roster", [courseid, sec_num, semester, year])
        roster = [
            row for row in cursor.fetchall()
            if row["grade"] is None
        ]

    finally:
        cursor.close()
        conn.close()

    return render_template(
        "instructor/submitGrades.html",
        roster=roster,
        courseid=courseid,
        sec_num=sec_num,
        semester=semester,
        year=year,
    )

@app.route("/instructor/submitGradesSubmit", methods=["POST"])
def submit_grades_submit():
    courseid = request.form.get("courseid")
    sec_num = request.form.get("sec_number")
    semester = request.form.get("semester")
    year = request.form.get("year")
    grades = request.form.getlist("grade")
    student_ids = request.form.getlist("student_id")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    try:
        for student_id, grade in zip(student_ids, grades):
            cursor.callproc("instructor_submit_grades", [student_id, courseid, sec_num, semester, year, grade])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("instructor/submitGrades.html", submitted=True)

@app.route("/instructor/changeGrades")
def change_grades():
    return render_template("instructor/changeGrades.html")

@app.route("/instructor/changeGradesRoster")
def change_grades_roster():
    courseid = request.args.get("courseid")
    sec_num = request.args.get("sec_number")
    semester = request.args.get("semester")
    year = request.args.get("year")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    roster = []

    cursor.execute("select instructor_id from instructor where user_id = %s", (session["user_id"]))
    instructor = cursor.fetchone()
    cursor.execute("select * from teaches where teaches_id = %s and course_id = %s and sec_number = %s and semester = %s and year = %s", (instructor["instructor_id"], courseid, sec_num, semester, year))
    teaches = cursor.fetchone()
    if teaches is None:
        cursor.close()
        conn.close()
        return render_template("instructor/submitGrades.html", error="You are not teaching this section.")


    try:
        cursor.callproc("instructor_check_section_roster", [courseid, sec_num, semester, year])
        roster = [
            row for row in cursor.fetchall()
            if row["grade"] is not None
        ]

    finally:
        cursor.close()
        conn.close()

    return render_template(
        "instructor/changeGrades.html",
        roster=roster,
        courseid=courseid,
        sec_num=sec_num,
        semester=semester,
        year=year,
    )

@app.route("/instructor/changeGradesSubmit", methods=["POST"])
def change_grades_submit():
    courseid = request.form.get("courseid")
    sec_num = request.form.get("sec_number")
    semester = request.form.get("semester")
    year = request.form.get("year")
    student_ids = request.form.getlist("student_id")
    updates = [
        (student_id, request.form.get(f"new_grade_{student_id}"))
        for student_id in student_ids
        if request.form.get(f"new_grade_{student_id}")
    ]

    if not updates:
        return render_template(
            "instructor/changeGrades.html",
            error="Select a replacement grade for at least one student.",
        ), 400

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    try:
        for student_id, grade in updates:
            cursor.callproc(
                "instructor_change_grades",
                [student_id, courseid, sec_num, semester, year, grade],
            )
            cursor.execute(
                """
                SELECT grade
                FROM takes
                WHERE takes_id = %s
                  AND course_id = %s
                  AND sec_number = %s
                  AND semester = %s
                  AND year = %s
                """,
                [student_id, courseid, sec_num, semester, year],
            )
            updated_row = cursor.fetchone()
            if updated_row is None or updated_row["grade"] != grade:
                conn.rollback()
                return render_template(
                    "instructor/changeGrades.html",
                    error=(
                        "A grade was not updated. Check that the selected "
                        "section and stored procedure match this database."
                    ),
                ), 409
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("instructor/changeGrades.html", submitted=True)

@app.route("/instructor/addStudentAsAdvisor")
def add_student_as_advisor():
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select instructor_id from instructor where user_id = %s", (session["user_id"]))
    instructor = cursor.fetchone()
    instructor_id = instructor["instructor_id"]
    cursor.execute("select s_id from advisor where i_id = %s", (instructor_id))
    all_students = cursor.fetchall()
    return render_template("instructor/addStudentAsAdvisor.html", all_students=all_students)

@app.route("/instructor/addStudentAsAdvisorSubmit", methods=["POST"])
def add_student_as_advisor_submit():
    student_id = request.form.get("student_id")
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select * from advisor where s_id = %s", (student_id))
    student = cursor.fetchone()
    if student:
        cursor.close()
        conn.close()
        return render_template("instructor/addStudentAsAdvisor.html", error="Student already has an advisor.")

    cursor.execute("select instructor_id from instructor where user_id = %s", (session["user_id"]))
    instructor = cursor.fetchone()
    instructor_id = instructor["instructor_id"]
    try:
        cursor.callproc("instructor_advise_student", [instructor_id, student_id])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("instructor/addStudentAsAdvisor.html", student = True)

@app.route("/instructor/removeStudentAsAdvisor")
def remove_student_as_advisor():
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select instructor_id from instructor where user_id = %s", (session["user_id"]))
    instructor = cursor.fetchone()
    instructor_id = instructor["instructor_id"]
    cursor.execute("select s_id from advisor where i_id = %s", (instructor_id))
    all_students = cursor.fetchall()
    return render_template("instructor/removeStudentAsAdvisor.html", all_students=all_students)

@app.route("/instructor/removeStudentAsAdvisorSubmit", methods=["POST"])
def remove_student_as_advisor_submit():
    student_id = request.form.get("student_id")
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select * from advisor where s_id = %s", (student_id))
    student = cursor.fetchone()
    if student is None:
        cursor.close()
        conn.close()
        return render_template("instructor/removeStudentAsAdvisor.html", error="Student is not assigned to this advisor.")

    cursor.execute("select instructor_id from instructor where user_id = %s", (session["user_id"]))
    instructor = cursor.fetchone()
    instructor_id = instructor["instructor_id"]
    try:
        cursor.callproc("instructor_unadvise_student", [instructor_id, student_id])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("instructor/removeStudentAsAdvisor.html", student = True)

@app.route("/instructor/modifyCoursePrerequisites")
def modify_course_prerequisites():
    return render_template("instructor/modifyCoursePrerequisites.html")

@app.route("/instructor/modifyCoursePrerequisitesData", methods=["POST"])
def modify_course_prerequisites_data():
    course_id = request.form.get("course")
    prereq_id = request.form.get("old_prerequisite")
    new_prereq_id = request.form.get("new_prerequisite")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select * from prereq where course_id = %s and prereq_id = %s", (course_id, prereq_id))
    prereq = cursor.fetchone()
    if prereq is None:
        cursor.close()
        conn.close()
        return render_template("instructor/modifyCoursePrerequisites.html", error="That prerequisite does not exist for that course.")

    try:
        cursor.callproc("instructor_modify_prereq", [course_id, prereq_id, course_id, new_prereq_id])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("instructor/modifyCoursePrerequisites.html", success=True)

@app.route("/instructor/removeStudentFromSection")
def remove_student_from_section():
    return render_template("instructor/removeStudentFromSection.html")

@app.route("/instructor/removeStudentFromSectionData", methods=["POST"])
def remove_student_from_section_data():
    course_id = request.form.get("courseid")
    sec_num = request.form.get("sec_number")
    semester = request.form.get("semester")
    year = request.form.get("year")
    student_id = request.form.get("student_id")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute(
        "select * from takes where takes_id = %s and course_id = %s and sec_number = %s and semester = %s and year = %s",
        (student_id, course_id, sec_num, semester, year)
    )
    enrollment = cursor.fetchone()
    if enrollment is None:
        cursor.close()
        conn.close()
        return render_template("instructor/removeStudentFromSection.html", error="Student is not enrolled in that section.")

    try:
        cursor.callproc("instructor_remove_student_from_section", [student_id, course_id, sec_num, semester, year])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("instructor/removeStudentFromSection.html", student=True)

@app.route("/instructor/checkSectionRoster")
def check_section_roster():
    return render_template("instructor/checkSectionRoster.html")

@app.route("/instructor/checkSectionRosterData", methods=["GET"])
def check_section_roster_data():
    courseid = request.args.get("courseid")
    sec_num = request.args.get("sec_number")
    semester = request.args.get("semester")
    year = request.args.get("year")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    roster = []

    try:
        cursor.callproc("instructor_check_section_roster", [courseid, sec_num, semester, year])
        roster = cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

    return render_template("instructor/checkSectionRoster.html", roster=roster)

@app.route("/instructor/checkSectionsTeaching")
def check_sections_teaching(): 
    return render_template("instructor/checkSectionsTeaching.html")

@app.route("/instructor/checkSectionsTeachingData", methods=["GET"])
def check_sections_teaching_data():
    semester = request.args.get("semester")
    year = request.args.get("year")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select instructor_id from instructor where user_id = %s", (session["user_id"]))
    instructor = cursor.fetchone()
    teaches_id = instructor["instructor_id"]

    try:
        cursor.callproc("instructor_check_sections_teaching", [teaches_id, semester, year])
        sections = cursor.fetchall()

    finally:
        cursor.close()
        conn.close()

    return render_template("instructor/checkSectionsTeaching.html", sections=sections)

@app.route("/instructor/modifyPersonalInformation")
def modify_personal_information():
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select first_name, middle_name, last_name, email from instructor where user_id = %s", (session["user_id"]))
    instructor = cursor.fetchone()
    return render_template("instructor/modifyPersonalInformation.html", instructor=instructor)

@app.route("/instructor/modifyPersonalInformationData", methods=["POST"])
def modify_personal_information_data():
    first_name = request.form["first_name"]
    middle_name = request.form["middle_name"]
    last_name = request.form["last_name"]
    email = request.form["email"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("select instructor_id from instructor where user_id = %s", (session["user_id"]))
    instructor = cursor.fetchone()
    instructor_id = instructor["instructor_id"]

    try:
        cursor.callproc("instructor_modify_information", [instructor_id, first_name, middle_name, last_name, email])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("instructor/modifyPersonalInformation.html", success=True, instructor=instructor)



# ===== ===== ===== ===== =====
# ENDPOINTS FOR STUDENT
# ===== ===== ===== ===== =====

# Student
@app.route("/student")
def student():
    return render_template("student/student.html")

@app.route("/student/registerForClass")
def register_for_class():
    return render_template("student/registerForClass.html")

@app.route("/student/registerForClassData", methods=["GET"])
def register_for_class_data():
    course_id = request.args.get("courseid")
    section_number = request.args.get("sec_number")
    semester = request.args.get("semester")
    year = request.args.get("year")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select student_id from student where user_id = %s", (session["user_id"]))
    student = cursor.fetchone()
    student_id = student["student_id"]

    try:
        cursor.callproc("student_register_for_class", [student_id, course_id, section_number, semester, year])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("student/registerForClass.html", success=True)

@app.route("/student/dropClass")
def drop_class():
    return render_template("student/dropClass.html")

@app.route("/student/dropClassData", methods=["GET"])
def drop_class_data():
    course_id = request.args.get("courseid")
    section_number = request.args.get("sec_number")
    semester = request.args.get("semester")
    year = request.args.get("year")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select student_id from student where user_id = %s", (session["user_id"]))
    student = cursor.fetchone()
    student_id = student["student_id"]

    try:
        cursor.callproc("student_drop_class", [student_id, course_id, section_number, semester, year])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("student/dropClass.html", success=True)

@app.route("/student/checkFinalGrades")
def check_final_grades():
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select student_id from student where user_id = %s", (session["user_id"]))
    student = cursor.fetchone()
    student_id = student["student_id"]  

    try:
        cursor.callproc("student_check_grades", (student_id,))
        grades = cursor.fetchall()
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
    
    return render_template("student/checkFinalGrades.html", grades=grades)

@app.route("/student/checkCourses")
def check_courses():
    return render_template("student/checkCourses.html")

@app.route("/student/checkCoursesData", methods=["GET"])
def check_courses_data():
    semester = request.args.get("semester")
    year = request.args.get("year")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select student_id from student where user_id = %s", (session["user_id"]))
    student = cursor.fetchone()
    student_id = student["student_id"]

    try:
        cursor.callproc("student_check_courses", (student_id, semester, year))
        courses = cursor.fetchall()
        if not courses:
            return render_template("student/checkCourses.html", error="No courses found for the specified semester and year.")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("student/checkCourses.html", courses=courses)

@app.route("/student/checkSectionInformation")
def check_section_information():
    return render_template("student/checkSectionInformation.html")

@app.route("/student/checkSectionInformationData", methods=["GET"])
def check_section_information_data():
    course_id = request.args.get("courseid")
    section_number = request.args.get("sec_number")
    semester = request.args.get("semester")
    year = request.args.get("year")

    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    try:
        cursor.callproc("student_check_section_information", (course_id, section_number, semester, year))
        section_info = cursor.fetchall()

        if not section_info:
            return render_template("student/checkSectionInformation.html", error="Section not found.")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("student/checkSectionInformation.html", section_info=section_info)

@app.route("/student/checkAdvisorInformation")
def check_advisor_information():
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)

    cursor.execute("select student_id from student where user_id = %s", (session["user_id"]))
    student = cursor.fetchone()
    student_id = student["student_id"]  

    try:
        cursor.callproc("student_check_advisor_information", (student_id,))
        advisor = cursor.fetchone()
        if not advisor:
            return render_template("student/checkAdvisorInformation.html", error="Advisor not found.")
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()
    
    return render_template("student/checkAdvisorInformation.html", advisor=advisor)

@app.route("/student/modifyInformation")
def modify_information():
    conn = get_db_connection()
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute("select first_name, middle_name, last_name, email from student where user_id = %s", (session["user_id"]))
    student = cursor.fetchone()
    return render_template("student/modifyInformation.html", student=student)

@app.route("/student/modifyInformationData", methods=["POST"])
def modify_information_data():
    first_name = request.form["first_name"]
    middle_name = request.form["middle_name"]
    last_name = request.form["last_name"]
    email = request.form["email"]

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("select student_id from student where user_id = %s", (session["user_id"]))
    student = cursor.fetchone()
    student_id = student["student_id"]

    try:
        cursor.callproc("student_modify_information", [student_id, first_name, middle_name, last_name, email])
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()

    return render_template("student/modifyInformation.html", success=True, student=student)






# ===== ===== ===== ===== =====
# MAIN FUNCTION
# ===== ===== ===== ===== =====
if __name__ == "__main__":
    app.run(debug=True)

