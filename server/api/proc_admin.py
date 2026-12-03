from flask import render_template, redirect, url_for, request, session
from db.connection import get_db_connection


# Functionalities for Admin


# CRUD_Instructor
def read_all_instructors():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("all_instructors_read")
            instructors = cursor.fetchall()

        return render_template("admin/crud_instructor.html",
            instructors=instructors,
            instructor=None,
        )
    
    finally:
        db.close()


def read_instructor(instructor_id):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("instructor_read", [instructor_id])
            instructor = cursor.fetchone()
            cursor.callproc("all_instructors_read")
            instructors = cursor.fetchall()

        return render_template("admin/crud_instructor.html",
            instructors=instructors,
            instructor=instructor,
        )
    
    finally:
        db.close()


def create_instructor():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            instructor_id = request.form.get("instructor_id")
            first_name = request.form.get("first_name")
            middle_name = request.form.get("middle_name")
            last_name = request.form.get("last_name")
            email = request.form.get("email")
            dept_id = request.form.get("dept_id")
            salary = float(request.form.get("salary"))
            user_id = request.form.get("user_id")

            try:
                cursor.callproc("instructor_create",
                    [instructor_id, first_name, middle_name, last_name, 
                     email, dept_id, salary, user_id],
                )
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_instructors"))
    
    finally:
        db.close()


def update_instructor():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            if request.method == "POST":
                instructor_id = request.form.get("instructor_id")
                first_name = request.form.get("first_name")
                middle_name = request.form.get("middle_name") or None
                last_name = request.form.get("last_name")
                email = request.form.get("email")
                dept_id = request.form.get("dept_id")
                salary = float(request.form.get("salary", 0))

                try:
                    cursor.callproc("instructor_update",
                        [instructor_id, first_name, middle_name, last_name,
                         email, dept_id, salary],
                    )
                    db.commit()

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_instructors"))

            instructor_id = request.args.get("instructor_id")
            if instructor_id:
                cursor.callproc("instructor_read", [instructor_id])
                instructor = cursor.fetchone()
            else:
                instructor = None
            cursor.callproc("all_instructors_read")
            instructors = cursor.fetchall()

        return render_template("admin/crud_instructor.html",
            instructors=instructors,
            instructor=instructor,
        )
    
    finally:
        db.close()


def delete_instructor():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            instructor_id = request.form.get("instructor_id") or request.args.get("instructor_id")
            if not instructor_id:
                return redirect(url_for("admin_read_all_instructors"))

            try:
                cursor.callproc("instructor_delete", [instructor_id])
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_instructors"))
    
    finally:
        db.close()



# CRUD_Student
def read_all_students():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("all_students_read")
            students = cursor.fetchall()

        return render_template("admin/crud_student.html",
            students=students,
            student=None,
        )
    finally:
        db.close()


def read_student(student_id):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("student_read", [student_id])
            student = cursor.fetchone()
            cursor.callproc("all_students_read")
            students = cursor.fetchall()

        return render_template("admin/crud_student.html",
            students=students,
            student=student,
        )
    
    finally:
        db.close()


def create_student():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            student_id = request.form.get("student_id")
            first_name = request.form.get("first_name")
            middle_name = request.form.get("middle_name") or None
            last_name = request.form.get("last_name")
            email = request.form.get("email")
            dept_id = request.form.get("dept_id")
            tot_cred = int(request.form.get("tot_cred", 0))
            user_id = request.form.get("user_id") or None

            try:
                cursor.callproc(
                    "student_create",
                    [student_id, first_name, middle_name, last_name, 
                     email, dept_id, tot_cred, user_id], )
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_students"))
    
    finally:
        db.close()


def update_student():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            if request.method == "POST":
                student_id = request.form.get("student_id")
                first_name = request.form.get("first_name")
                middle_name = request.form.get("middle_name") or None
                last_name = request.form.get("last_name")
                email = request.form.get("email")
                dept_id = request.form.get("dept_id")
                tot_cred = int(request.form.get("tot_cred", 0))

                try:
                    cursor.callproc("student_update",
                        [student_id, first_name, middle_name,
                         last_name, email, dept_id, tot_cred], )
                    db.commit()

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_students"))

            student_id = request.args.get("student_id")
            if student_id:
                cursor.callproc("student_read", [student_id])
                student = cursor.fetchone()
            else:
                student = None
            cursor.callproc("all_students_read")
            students = cursor.fetchall()

        return render_template("admin/crud_student.html",
            students=students,
            student=student, )
    
    finally:
        db.close()


def delete_student():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            student_id = request.form.get("student_id") or request.args.get("student_id")
            if not student_id:
                return redirect(url_for("admin_read_all_students"))

            try:
                cursor.callproc("student_delete", [student_id])
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_students"))
    
    finally:
        db.close()



# CRUD_Course
def read_all_courses():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("all_courses_read")
            courses = cursor.fetchall()

        return render_template("admin/crud_course.html",
            courses=courses,
            course=None,
        )
    finally:
        db.close()


def read_course(course_id):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("course_read", [course_id])
            course = cursor.fetchone()
            cursor.callproc("all_courses_read")
            courses = cursor.fetchall()

        return render_template("admin/crud_course.html",
            courses=courses,
            course=course,
        )
    finally:
        db.close()


def create_course():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            course_id = request.form.get("course_id")
            title = request.form.get("title")
            dept_id = request.form.get("dept_id")
            credits = int(request.form.get("credits", 0))

            try:
                cursor.callproc("course_create",
                    [course_id, title, dept_id, credits],
                )
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_courses"))
    
    finally:
        db.close()


def update_course():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            if request.method == "POST":
                course_id = request.form.get("course_id")
                title = request.form.get("title")
                dept_id = request.form.get("dept_id")
                credits = int(request.form.get("credits", 0))

                try:
                    cursor.callproc("course_update",
                        [course_id, title, dept_id, credits],
                    )
                    db.commit()

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_courses"))

            course_id = request.args.get("course_id")
            if course_id:
                cursor.callproc("course_read", [course_id])
                course = cursor.fetchone()
            else:
                course = None
            cursor.callproc("all_courses_read")
            courses = cursor.fetchall()

        return render_template("admin/crud_course.html",
            courses=courses,
            course=course,
        )
    
    finally:
        db.close()


def delete_course():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            course_id = request.form.get("course_id") or request.args.get("course_id")
            if not course_id:
                return redirect(url_for("admin_read_all_courses"))

            try:
                cursor.callproc("course_delete", [course_id])
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_courses"))
    
    finally:
        db.close()


# CRUD_Department
def read_all_departments():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("all_departments_read")
            departments = cursor.fetchall()

        return render_template("admin/crud_department.html",
            departments=departments,
            department=None,
        )
    
    finally:
        db.close()


def read_department(dept_id):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("department_read", [dept_id])
            department = cursor.fetchone()
            cursor.callproc("all_departments_read")
            departments = cursor.fetchall()

        return render_template("admin/crud_department.html",
            departments=departments,
            department=department, 
        )
    
    finally:
        db.close()


def create_department():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            dept_id = request.form.get("dept_id")
            dept_building = request.form.get("dept_building")
            budget = float(request.form.get("budget", 0))
            dept_name = request.form.get("dept_name")

            try:
                cursor.callproc("department_create",
                    [dept_id, dept_building, budget, dept_name],
                )
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_departments"))
    
    finally:
        db.close()


def update_department():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            if request.method == "POST":
                dept_id = request.form.get("dept_id")
                dept_building = request.form.get("dept_building")
                budget = float(request.form.get("budget", 0))
                dept_name = request.form.get("dept_name")

                try:
                    cursor.callproc("department_update",
                        [dept_id, dept_building, budget, dept_name],
                    )
                    db.commit()

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_departments"))

            dept_id = request.args.get("dept_id")
            if dept_id:
                cursor.callproc("department_read", [dept_id])
                department = cursor.fetchone()
            else:
                department = None
            cursor.callproc("all_departments_read")
            departments = cursor.fetchall()

        return render_template("admin/crud_department.html",
            departments=departments,
            department=department, 
        )
    
    finally:
        db.close()


def delete_department():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            dept_id = request.form.get("dept_id") or request.args.get("dept_id")
            if not dept_id:
                return redirect(url_for("admin_read_all_departments"))

            try:
                cursor.callproc("department_delete", [dept_id])
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_departments"))
    
    finally:
        db.close()


# CRUD_Classroom
def read_all_classrooms():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("all_classrooms_read")
            classrooms = cursor.fetchall()

        return render_template("admin/crud_classroom.html",
            classrooms=classrooms,
            classroom=None,
        )
    
    finally:
        db.close()


def read_classroom(building, room_number):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("classroom_read", [building, room_number])
            classroom = cursor.fetchone()
            cursor.callproc("all_classrooms_read")
            classrooms = cursor.fetchall()

        return render_template("admin/crud_classroom.html",
            classrooms=classrooms,
            classroom=classroom,
        )
    
    finally:
        db.close()


def create_classroom():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            building = request.form.get("building")
            room_number = request.form.get("room_number")
            capacity = int(request.form.get("capacity", 0))

            try:
                cursor.callproc("classroom_create",
                    [building, room_number, capacity],
                )
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_classrooms"))
    
    finally:
        db.close()


def update_classroom():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            if request.method == "POST":
                building = request.form.get("building")
                room_number = request.form.get("room_number")
                capacity = int(request.form.get("capacity", 0))

                try:
                    cursor.callproc("classroom_update",
                        [building, room_number, capacity],
                    )
                    db.commit()

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_classrooms"))

            building = request.args.get("building")
            room_number = request.args.get("room_number")
            if building and room_number:
                cursor.callproc("classroom_read", [building, room_number])
                classroom = cursor.fetchone()
            else:
                classroom = None
            cursor.callproc("all_classrooms_read")
            classrooms = cursor.fetchall()

        return render_template("admin/crud_classroom.html",
            classrooms=classrooms,
            classroom=classroom,
        )
    
    finally:
        db.close()


def delete_classroom():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            building = request.form.get("building") or request.args.get("building")
            room_number = request.form.get("room_number") or request.args.get("room_number")
            if not building or not room_number:
                return redirect(url_for("admin_read_all_classrooms"))

            try:
                cursor.callproc("classroom_delete", [building, room_number])
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_classrooms"))
    
    finally:
        db.close()



# CRUD_Section
def read_all_sections():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("all_sections_read")
            sections = cursor.fetchall()

        return render_template("admin/crud_section.html",
            sections=sections,
            section=None,
        )
    finally:
        db.close()


def read_section(course_id, sec_number, semester, year):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("section_read", [course_id, sec_number, semester, year])
            section = cursor.fetchone()
            cursor.callproc("all_sections_read")
            sections = cursor.fetchall()

        return render_template("admin/crud_section.html",
            sections=sections,
            section=section,
        )
    finally:
        db.close()


def create_section():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            course_id = request.form.get("course_id")
            sec_number = request.form.get("sec_number")
            semester = request.form.get("semester")
            year = int(request.form.get("year", 0))
            building = request.form.get("building") or None
            room_number = request.form.get("room_number") or None
            time_slot = request.form.get("time_slot") or None

            try:
                cursor.callproc("section_create",
                    [course_id, sec_number, semester, year,
                     building, room_number, time_slot],
                )
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_sections"))
    finally:
        db.close()


def update_section():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            if request.method == "POST":
                course_id = request.form.get("course_id")
                sec_number = request.form.get("sec_number")
                semester = request.form.get("semester")
                year = int(request.form.get("year", 0))
                building = request.form.get("building") or None
                room_number = request.form.get("room_number") or None
                time_slot = request.form.get("time_slot") or None

                try:
                    cursor.callproc("section_update",
                        [course_id, sec_number, semester, year,
                         building, room_number, time_slot],
                    )
                    db.commit()

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_sections"))

            course_id = request.args.get("course_id")
            sec_number = request.args.get("sec_number")
            semester = request.args.get("semester")
            year = request.args.get("year")
            if course_id and sec_number and semester and year:
                cursor.callproc("section_read", [course_id, sec_number, semester, int(year)])
                section = cursor.fetchone()
            else:
                section = None
            cursor.callproc("all_sections_read")
            sections = cursor.fetchall()

        return render_template("admin/crud_section.html",
            sections=sections,
            section=section,
        )
    
    finally:
        db.close()


def delete_section():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            course_id = request.form.get("course_id") or request.args.get("course_id")
            sec_number = request.form.get("sec_number") or request.args.get("sec_number")
            semester = request.form.get("semester") or request.args.get("semester")
            year = request.form.get("year") or request.args.get("year")
            if not (course_id and sec_number and semester and year):
                return redirect(url_for("admin_read_all_sections"))

            try:
                cursor.callproc("section_delete", [course_id, sec_number, semester, int(year)])
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_sections"))
    
    finally:
        db.close()



# CRUD_Timeslot
def read_all_time_slots():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.execute("SELECT * FROM time_slot")
            time_slots = cursor.fetchall()

        return render_template("admin/crud_timeslot.html",
            time_slots=time_slots,
            time_slot=None,
        )
    
    finally:
        db.close()


def read_time_slot(time_slot_id):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("time_slot_read", [time_slot_id])
            time_slot = cursor.fetchone()
            cursor.execute("SELECT * FROM time_slot")
            time_slots = cursor.fetchall()

        return render_template("admin/crud_timeslot.html",
            time_slots=time_slots,
            time_slot=time_slot,
        )
    
    finally:
        db.close()


def create_time_slot():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            time_slot_id = request.form.get("time_slot_id")
            day = request.form.get("day")
            start_time = request.form.get("start_time")
            end_time = request.form.get("end_time")

            try:
                cursor.callproc("time_slot_create",
                    [time_slot_id, day, start_time, end_time],
                )
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_time_slots"))
    
    finally:
        db.close()


def update_time_slot():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            if request.method == "POST":
                time_slot_id = request.form.get("time_slot_id")
                day = request.form.get("day")
                start_time = request.form.get("start_time")
                end_time = request.form.get("end_time")

                try:
                    cursor.callproc("time_slot_update",
                        [time_slot_id, day, start_time, end_time],
                    )
                    db.commit()

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_time_slots"))

            time_slot_id = request.args.get("time_slot_id")
            if time_slot_id:
                cursor.callproc("time_slot_read", [time_slot_id])
                time_slot = cursor.fetchone()
            else:
                time_slot = None
            cursor.execute("SELECT * FROM time_slot")
            time_slots = cursor.fetchall()

        return render_template("admin/crud_timeslot.html",
            time_slots=time_slots,
            time_slot=time_slot,
        )
    
    finally:
        db.close()


def delete_time_slot():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            time_slot_id = request.form.get("time_slot_id") or request.args.get("time_slot_id")
            if not time_slot_id:
                return redirect(url_for("admin_read_all_time_slots"))

            try:
                cursor.callproc("time_slot_delete", [time_slot_id])
                db.commit()

            except Exception:
                db.rollback()
                raise

        return redirect(url_for("admin_read_all_time_slots"))
    finally:
        db.close()



# Assign/modify/remove teachers to classes
def assign_instructorToSection():
    db = get_db_connection()

    try:
        teaches_id = request.form.get("teaches_id")
        instructor_id = request.form.get("instructor_id")
        course_id = request.form.get("course_id")
        sec_number = request.form.get("sec_number")
        semester = request.form.get("semester")
        year = int(request.form.get("year"))

        with db.cursor() as cursor:
            try:
                cursor.callproc("inst_to_sec_assign",
                                [teaches_id, instructor_id, course_id, sec_number, semester, year],)
                db.commit()

            except Exception:
                db.rollback()
                raise
            
            return redirect(url_for("admin_instructor_to_section")) 
    
    finally:
        db.close()

    

def modify_instructorToSection():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            if request.method == "POST":
                teaches_id = request.form.get("teaches_id")
                instructor_id = request.form.get("instructor_id")
                course_id = request.form.get("course_id")
                sec_number = request.form.get("sec_number")
                semester = request.form.get("semester")
                year = int(request.form.get("year"))

                try:
                    cursor.callproc("inst_to_sec_modify",
                                    [teaches_id, instructor_id, course_id, sec_number, semester, year], )
                    db.commit()

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_instructor_to_section")) 

            teaches_id = request.args.get("teaches_id")
            cursor.execute("SELECT * FROM teaches WHERE teaches_id = %s", (teaches_id,))
            teaches = cursor.fetchone()

        return render_template("admin/instructorToSection.html", teaches=teaches)

    finally:
        db.close()


def remove_instructorToSection(teaches_id):
    db = get_db_connection()

    try:
        teaches_id = request.form.get("teaches_id")

        with db.cursor() as cursor:
            try:
                cursor.callproc("inst_to_sec_remove", [teaches_id])
                db.commit()

            except Exception:
                db.rollback()
                raise
            
        return redirect(url_for("admin_instructor_to_section"))
    
    finally:
        db.close()



# Modify personal information, except ID
def modifyPersonalInformation():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            success = False

            if request.method == "POST":
                first_name = request.form.get("first_name")
                middle_name = request.form.get("middle_name") or None
                last_name = request.form.get("last_name")
                email = request.form.get("email")

                cursor.execute(
                    """
                    SELECT admin_id
                    FROM admin
                    WHERE user_id = %s
                    """,
                    (session["user_id"],)
                )
                admin_row = cursor.fetchone()
                admin_id = admin_row["admin_id"]

                try:
                    cursor.callproc("admin_modify_information",
                                    [admin_id, first_name, middle_name, last_name, email])
                    db.commit()
                    success = True

                except Exception:
                    db.rollback()
                    raise

            cursor.execute(
                """
                SELECT first_name, middle_name, last_name, email
                FROM admin
                WHERE user_id = %s
                """,
                (session["user_id"],)
            )
            admin = cursor.fetchone()

        return render_template("admin/modifyPersonalInfo.html", admin=admin, success=success)
    
    finally:
        db.close()
