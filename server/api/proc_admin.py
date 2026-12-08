from flask import flash, render_template, redirect, url_for, request, session
from db.connection import get_db_connection
from decimal import Decimal
import pymysql


# Functionalities for Admin
def dropdown_departments(cursor):
    cursor.callproc("all_departments_read")
    return cursor.fetchall()



# CRUD_Instructor
def read_all_instructors():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("all_instructors_read")
            instructors = cursor.fetchall()

            departments = dropdown_departments(cursor)

        return render_template("admin/crud_instructor.html",
            instructors=instructors,
            instructor=None,
            departments=departments,
        )
    
    finally:
        db.close()


def read_instructor(instructor_id):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("instructor_read", [instructor_id])
            instructor = cursor.fetchone()


            # If instructor_id does not exit, flash returns an error message
            if not instructor:
                flash(f"Invalid Instructor ID: '{instructor_id}' does not exist.")
                return redirect(url_for("admin_read_all_instructors"))


            cursor.callproc("all_instructors_read")
            instructors = cursor.fetchall()

            departments = dropdown_departments(cursor)

        return render_template("admin/crud_instructor.html",
            instructors=instructors,
            instructor=instructor,
            departments=departments,
        )
    
    finally:
        db.close()


def create_instructor():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            instructor_id = request.form.get("instructor_id")
            first_name = request.form.get("first_name")
            middle_name = (request.form.get("middle_name") or "").strip()
            last_name = request.form.get("last_name")
            email = request.form.get("email")
            dept_id = request.form.get("dept_id")
            salary = Decimal(request.form.get("salary"))
            
            user_id = (request.form.get("user_id") or "").strip() or None


            ########## Check duplicate instructor_id & email ##########
            cursor.callproc("all_instructors_read")
            instructors = cursor.fetchall()
            cursor.nextset()      # Flush cursor buffer from called procedure

            for row in instructors:
                if row["instructor_id"] == instructor_id:
                    flash(f"Instructor ID '{instructor_id}' already exists.")
                    return redirect(url_for("admin_read_all_instructors"))
                
                if row["email"] == email:
                    flash(f"Email '{email}' already exists.")
                    return redirect(url_for("admin_read_all_instructors"))
            ########## ########## ########## ########## ########## ##########


            try:
                cursor.callproc("instructor_create",
                    [instructor_id, first_name, middle_name, last_name, 
                     email, dept_id, salary, user_id],
                )
                db.commit()


            except pymysql.IntegrityError as e:
                db.rollback()
                if e.args[0] == 1062:
                    flash(f"Duplicate entry: Instructor ID or Email already exists.")
                else:
                   flash(f"Database constraint error: Invalid input or referenced record.")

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

            instructor_id = (
                request.form.get("instructor_id")
                if request.method == "POST"
                else request.args.get("instructor_id")
            )

            # Read instructor once for both GET (Load) and POST (Update)
            instructor = None
            if instructor_id:
                # Search an existing instructor
                cursor.callproc("instructor_read", [instructor_id])
                instructor = cursor.fetchone()

            # Validate instructor_id once
            if (request.method == "POST" or instructor_id) and not instructor:
                flash(f"Invalid Instructor ID: '{instructor_id}' does not exist.")
                return redirect(url_for("admin_read_all_instructors"))


            if request.method == "POST":
                instructor_id = request.form.get("instructor_id")
                first_name = request.form.get("first_name")
                middle_name = (request.form.get("middle_name") or "").strip()
                last_name = request.form.get("last_name")
                email = request.form.get("email")
                dept_id = request.form.get("dept_id")
                salary = Decimal(request.form.get("salary", 0))


                ########## Check duplicate email ##########
                cursor.callproc("all_instructors_read")
                instructors = cursor.fetchall()
                cursor.nextset()      # Flush cursor buffer from called procedure

                for row in instructors:
                    if row["instructor_id"] != instructor_id and row["email"].lower() == email.lower():
                        flash(f"Email '{email}' already exists.")
                        return redirect(url_for("admin_read_all_instructors"))
                ########## ########## ########## ##########


                try:
                    cursor.callproc("instructor_update",
                        [instructor_id, first_name, middle_name, last_name,
                         email, dept_id, salary],
                    )
                    db.commit()

                except pymysql.IntegrityError as e:
                    db.rollback()
                    if e.args[0] == 1062:
                        flash(f"Duplicate entry: Instructor ID or Email already exists.")
                    else:
                       flash(f"Database constraint error: Invalid input or referenced record.")

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_instructors"))

            # "GET" -- Load
            cursor.callproc("all_instructors_read")
            instructors = cursor.fetchall()

            departments = dropdown_departments(cursor)

        return render_template("admin/crud_instructor.html",
            instructors=instructors,
            instructor=instructor,
            departments=departments,
        )
    
    finally:
        db.close()


def delete_instructor():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            instructor_id = request.form.get("instructor_id") or request.args.get("instructor_id")

            # Validate invalid input
            cursor.execute(
                """
                SELECT *
                FROM instructor
                WHERE instructor_id = %s
                """,
                (instructor_id,),
            )
            if not cursor.fetchone():
                flash("Invalid Instructor: Instructor ID is missing or does not exist.")
                return redirect(url_for("admin_read_all_instructors"))


            ########## ########## ########## ########## ########## ########## #########
            # DB Constraint: Prevent deletion if instructor is assigned to teach a class or assigned as an advisor
            # class
            cursor.execute(
                """
                SELECT *
                FROM teaches
                WHERE teaches_id = %s
                """,
                (instructor_id,),
            )
            if cursor.fetchone():
                flash(f"Cannot delete instructor: currently assigned to teach a class.")
                return redirect(url_for("admin_read_all_instructors"))

            # advisor
            cursor.execute(
                """
                SELECT *
                FROM advisor
                WHERE i_ID = %s
                """,
                (instructor_id,),
            )
            if cursor.fetchone():
                flash("Cannot delete instructor: currently assigned as an advisor to students.")
                return redirect(url_for("admin_read_all_instructors"))
            ########## ########## ########## ########## ########## ########## #########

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

            departments = dropdown_departments(cursor)

        return render_template("admin/crud_student.html",
            students=students,
            student=None,
            departments=departments,
        )
    
    finally:
        db.close()


def read_student(student_id):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("student_read", [student_id])
            student = cursor.fetchone()


            # If student_id does not exit, flash returns an error message
            if not student:
                flash(f"Invalid Student ID: '{student_id}' does not exist.")
                return redirect(url_for("admin_read_all_students"))


            cursor.callproc("all_students_read")
            students = cursor.fetchall()

            departments = dropdown_departments(cursor)

        return render_template("admin/crud_student.html",
            students=students,
            student=student,
            departments=departments,
        )
    
    finally:
        db.close()


def create_student():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            student_id = request.form.get("student_id")
            first_name = request.form.get("first_name")
            middle_name = (request.form.get("middle_name") or "").strip()
            last_name = request.form.get("last_name")
            email = request.form.get("email")
            dept_id = request.form.get("dept_id")
            tot_cred = int(request.form.get("tot_cred", 0))

            user_id = (request.form.get("user_id") or "").strip() or None


            ########## Check duplicate student_id & email ##########
            cursor.callproc("all_students_read")
            students = cursor.fetchall()
            cursor.nextset()      # Flush cursor buffer from called procedure

            for row in students:
                if row["student_id"] == student_id:
                    flash(f"Student ID '{student_id}' already exists.")
                    return redirect(url_for("admin_read_all_students"))

                if row["email"].lower() == email.lower():
                    flash(f"Email '{email}' already exists.")
                    return redirect(url_for("admin_read_all_students"))
            ########## ########## ########## ########## ########## ##########


            try:
                cursor.callproc(
                    "student_create",
                    [student_id, first_name, middle_name, last_name, 
                     email, dept_id, tot_cred, user_id], )
                db.commit()


            except pymysql.IntegrityError as e:
                db.rollback()
                if e.args[0] == 1062:
                    flash(f"Duplicate entry: Student ID or Email already exists.")
                else:
                   flash(f"Database constraint error: Invalid input or referenced record.")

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

            student_id = (
                request.form.get("student_id")
                if request.method == "POST"
                else request.args.get("student_id")
            )

            # Read student once for both GET (Load) and POST (Update)
            student = None
            if student_id:
                # Search an existing student
                cursor.callproc("student_read", [student_id])
                student = cursor.fetchone()

            # Validate student_id once
            if (request.method == "POST" or student_id) and not student:
                flash(f"Invalid Student ID: '{student_id}' does not exist.")
                return redirect(url_for("admin_read_all_students"))


            if request.method == "POST":
                student_id = request.form.get("student_id")
                first_name = request.form.get("first_name")
                middle_name = (request.form.get("middle_name") or "").strip()
                last_name = request.form.get("last_name")
                email = request.form.get("email")
                dept_id = request.form.get("dept_id")
                tot_cred = int(request.form.get("tot_cred", 0))


                # Search an existing user_id
                user_id = student["user_id"]


                ########## Check duplicate email ##########
                cursor.callproc("all_students_read")
                students = cursor.fetchall()
                cursor.nextset()      # Flush cursor buffer from called procedure

                for row in students:
                    if row["student_id"] != student_id and row["email"].lower() == email.lower():
                        flash(f"Email '{email}' already exists.")
                        return redirect(url_for("admin_read_all_students"))
                ########## ########## ########## ##########


                try:
                    cursor.callproc("student_update",
                        [student_id, first_name, middle_name,
                         last_name, email, dept_id, tot_cred, user_id], )
                    db.commit()

                
                except pymysql.IntegrityError as e:
                    db.rollback()
                    if e.args[0] == 1062:
                        flash(f"Duplicate entry: Student ID or Email already exists.")
                    else:
                        flash(f"Database constraint error: Invalid input or referenced record.")

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_students"))

            # "GET" -- Load
            cursor.callproc("all_students_read")
            students = cursor.fetchall()

            departments = dropdown_departments(cursor)

        return render_template("admin/crud_student.html",
            students=students,
            student=student,
            departments=departments,
        )
    
    finally:
        db.close()


def delete_student():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            student_id = request.form.get("student_id") or request.args.get("student_id")

            # Validate invalid input
            cursor.execute(
                """
                SELECT *
                FROM student
                WHERE student_id = %s
                """,
                (student_id,),
            )
            if not cursor.fetchone():
                flash("Invalid Student: Student ID is missing or does not exist.")
                return redirect(url_for("admin_read_all_students"))

            
            ########## ########## ########## ########## ########## ########## #########
            # DB Constraint: Prevent deletion if student is currently enrolled
            cursor.execute(
                """
                SELECT *
                FROM takes
                WHERE takes_id = %s AND status = 'enrolled'
                """,
                (student_id,),
            )
            if cursor.fetchone():
                flash(f"Cannot delete student: currently enrolled in a class.")
                return redirect(url_for("admin_read_all_students"))
            ########## ########## ########## ########## ########## ########## #########
            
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

            departments = dropdown_departments(cursor)

        return render_template("admin/crud_course.html",
            courses=courses,
            course=None,
            departments=departments,
        )
    finally:
        db.close()


def read_course(course_id):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("course_read", [course_id])
            course = cursor.fetchone()

            # If course_id does not exist, flash returns an error message
            if not course:
                flash(f"Invalid Course ID: '{course_id}' does not exist.")
                return redirect(url_for("admin_read_all_courses"))

            cursor.callproc("all_courses_read")
            courses = cursor.fetchall()

            departments = dropdown_departments(cursor)

        return render_template("admin/crud_course.html",
            courses=courses,
            course=course,
            departments=departments,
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


            ########## Check duplicate course_id & (title, dept_id) ##########
            cursor.callproc("all_courses_read")
            courses = cursor.fetchall()
            cursor.nextset()      # Flush cursor buffer from called procedure

            for row in courses:
                if row["course_id"] == course_id:
                    flash(f"Course ID '{course_id}' already exists.")
                    return redirect(url_for("admin_read_all_courses"))

                if ( (row["title"] or "") == (title or "")
                    and (row["dept_id"] or "") == (dept_id or "") ):
                    flash(f"Course '{title}' in department '{dept_id}' already exists.")
                    return redirect(url_for("admin_read_all_courses"))
            ########## ########## ########## ########## ########## ##########


            try:
                cursor.callproc("course_create",
                    [course_id, title, dept_id, credits],
                )
                db.commit()


            except pymysql.IntegrityError as e:
                db.rollback()
                if e.args[0] == 1062:
                    flash(f"Duplicate entry: Course ID or Title/Department already exists.")
                else:
                    flash(f"Database constraint error: Invalid input or referenced record.")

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
            course_id = (
                request.form.get("course_id")
                if request.method == "POST"
                else request.args.get("course_id")
            )

            # Read course once for both GET (Load) and POST (Update)
            course = None
            if course_id:
                # Search an existing course
                cursor.callproc("course_read", [course_id])
                course = cursor.fetchone()
                cursor.nextset()      # Flush cursor buffer from called procedure

            # Validate course_id once
            if (request.method == "POST" or course_id) and not course:
                flash(f"Invalid Course ID: '{course_id}' does not exist.")
                return redirect(url_for("admin_read_all_courses"))
            

            if request.method == "POST":
                course_id = request.form.get("course_id")
                title = request.form.get("title")
                dept_id = request.form.get("dept_id")
                credits = int(request.form.get("credits", 0))


                ########## Check duplicate (title, dept_id) ##########
                cursor.callproc("all_courses_read")
                courses = cursor.fetchall()
                cursor.nextset()      # Flush cursor buffer from called procedure

                for row in courses:
                    if (row["course_id"] != course_id
                        and (row["title"] or "") == (title or "")
                        and (row["dept_id"] or "") == (dept_id or "")):
                        flash(f"Course '{title}' in department '{dept_id}' already exists.")
                        return redirect(url_for("admin_read_all_courses"))
                ########## ########## ########## ########## ##########


                try:
                    cursor.callproc("course_update",
                        [course_id, title, dept_id, credits],
                    )
                    db.commit()


                except pymysql.IntegrityError as e:
                    db.rollback()
                    if e.args[0] == 1062:
                        flash(f"Duplicate entry: Title and Department combination already exists.")
                    else:
                        flash(f"Database constraint error: Invalid input or referenced record.")

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_courses"))

            # "GET" -- Load
            cursor.callproc("all_courses_read")
            courses = cursor.fetchall()

            departments = dropdown_departments(cursor)

        return render_template("admin/crud_course.html",
            courses=courses,
            course=course,
            departments=departments,
        )
    
    finally:
        db.close()


def delete_course():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            course_id = request.form.get("course_id") or request.args.get("course_id")

            # Validate invalid input
            cursor.execute(
                """
                SELECT *
                FROM course
                WHERE course_id = %s
                """,
                (course_id,),
            )
            if not cursor.fetchone():
                flash("Invalid Course: Course ID is missing or does not exist.")
                return redirect(url_for("admin_read_all_courses"))

            ########## ########## ########## ########## ########## ########## #########
            # DB Constraint: Prevent deletion if sections or a prerequisite exist for this course
            # section
            cursor.execute(
                """
                SELECT *
                FROM section
                WHERE course_id = %s
                """,
                (course_id,),
            )
            if cursor.fetchone():
                flash("Cannot delete course: sections are currently scheduled for this course.")
                return redirect(url_for("admin_read_all_courses"))

            # prerequisite
            cursor.execute(
                """
                SELECT *
                FROM prereq
                WHERE prereq_id = %s
                """,
                (course_id,),
            )
            if cursor.fetchone():
                flash("Cannot delete course: it is linked as a prerequisite.")
                return redirect(url_for("admin_read_all_courses"))
            ########## ########## ########## ########## ########## ########## #########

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

            # If dept_id does not exist, flash returns an error message
            if not department:
                flash(f"Invalid Department ID: '{dept_id}' does not exist.")
                return redirect(url_for("admin_read_all_departments"))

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
            budget = Decimal(request.form.get("budget", 0))
            dept_name = request.form.get("dept_name")


            ########## Check duplicate dept_id & (dept_building, dept_name) ##########
            cursor.callproc("all_departments_read")
            departments = cursor.fetchall()
            cursor.nextset()      # Flush cursor buffer from called procedure

            for row in departments:
                if row["dept_id"] == dept_id:
                    flash(f"Department ID '{dept_id}' already exists.")
                    return redirect(url_for("admin_read_all_departments"))

                if ( (row["dept_building"] or "") == (dept_building or "")
                    and (row["dept_name"] or "") == (dept_name or "") ):
                    flash(f"Department '{dept_name}' in building '{dept_building}' already exists.")
                    return redirect(url_for("admin_read_all_departments"))
            ########## ########## ########## ########## ########## ########## ##########
            

            try:
                cursor.callproc("department_create",
                    [dept_id, dept_building, budget, dept_name],
                )
                db.commit()


            except pymysql.IntegrityError as e:
                db.rollback()
                if e.args[0] == 1062:
                    flash(f"Duplicate entry: Department ID or Building/Department Name already exists.")
                else:
                    flash(f"Database constraint error: Invalid input or referenced record.")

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
            dept_id = (
                request.form.get("dept_id")
                if request.method == "POST"
                else request.args.get("dept_id")
            )

            # Read department once for both GET (Load) and POST (Update)
            department = None
            if dept_id:
                cursor.callproc("department_read", [dept_id])
                department = cursor.fetchone()
                cursor.nextset()      # Flush cursor buffer from called procedure

            # Validate dept_id once
            if (request.method == "POST" or dept_id) and not department:
                flash(f"Invalid Department ID: '{dept_id}' does not exist.")
                return redirect(url_for("admin_read_all_departments"))

            if request.method == "POST":
                dept_id = request.form.get("dept_id")
                dept_building = request.form.get("dept_building")
                budget = Decimal(request.form.get("budget", 0))
                dept_name = request.form.get("dept_name")

                ########## Check duplicate (dept_building, dept_name) ##########
                cursor.callproc("all_departments_read")
                departments = cursor.fetchall()
                cursor.nextset()      # Flush cursor buffer from called procedure

                for row in departments:
                    if (row["dept_id"] != dept_id
                        and row["dept_building"] == dept_building
                        and row["dept_name"] == dept_name):
                        flash(f"Department '{dept_name}' in building '{dept_building}' already exists.")
                        return redirect(url_for("admin_read_all_departments"))
                ########## ########## ########## ########## ########## ##########


                try:
                    cursor.callproc("department_update",
                        [dept_id, dept_building, budget, dept_name],
                    )
                    db.commit()


                except pymysql.IntegrityError as e:
                    db.rollback()
                    if e.args[0] == 1062:
                        flash(f"Duplicate entry: Building and Department Name combination already exists.")
                    else:
                        flash(f"Database constraint error: Invalid input or referenced record.")

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_departments"))

            # "GET" -- Load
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

            # Validate invalid input
            cursor.execute(
                """
                SELECT *
                FROM department
                WHERE department_id = %s
                """,
                (dept_id,),
            )
            if not cursor.fetchone():
                flash("Invalid Department: Department ID is missing or does not exist.")
                return redirect(url_for("admin_read_all_departments"))


            ########## ########## ########## ########## ########## ########## #########
            # DB Constraint: Prevent deletion if instructors or students are assigned
            # instructor
            cursor.execute(
                """
                SELECT *
                FROM instructor
                WHERE dept_id = %s
                """,
                (dept_id,),
            )
            if cursor.fetchone():
                flash(f"Cannot delete department: instructors are still assigned.")
                return redirect(url_for("admin_read_all_departments"))
            
            # student
            cursor.execute(
                """
                SELECT *
                FROM student
                WHERE dept_id = %s
                """,
                (dept_id,),
            )
            if cursor.fetchone():
                flash("Cannot delete department: students are still enrolled in.")
                return redirect(url_for("admin_read_all_departments"))
            ########## ########## ########## ########## ########## ########## #########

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
            cursor.nextset()      # Flush cursor buffer from called procedure

            cursor.callproc("all_classrooms_read")
            classrooms = cursor.fetchall()


            if not classroom:
                building_exists = False
                room_exists = False

                for row in classrooms:
                    if row["building"] == building:
                        building_exists = True
                    if row["room_number"] == room_number:
                        room_exists = True

                if not building_exists and not room_exists:
                    flash(f"Invalid Building '{building}' and Room Number '{room_number}'.")
                elif not building_exists:
                    flash(f"Invalid Building: '{building}'.")
                elif not room_exists:
                    flash(f"Invalid Room Number: '{room_number}'.")
                else:
                    flash(f"Invalid Classroom: Room '{room_number}' does not exist in Building '{building}'.")
                return redirect(url_for("admin_read_all_classrooms"))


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


            ########## Check duplicate (building, room_number) ##########
            cursor.callproc("all_classrooms_read")
            classrooms = cursor.fetchall()
            cursor.nextset()      # Flush cursor buffer from called procedure

            for row in classrooms:
                if row["building"] == building and row["room_number"] == room_number:
                    flash(f"Classroom '{building} {room_number}' already exists.")
                    return redirect(url_for("admin_read_all_classrooms"))
            ########## ########## ########## ########## ########## ########


            try:
                cursor.callproc("classroom_create",
                    [building, room_number, capacity],
                )
                db.commit()


            except pymysql.IntegrityError as e:
                db.rollback()
                if e.args[0] == 1062:
                    flash(f"Duplicate entry: Building and Room Number already exists.")
                else:
                    flash(f"Database constraint error: Invalid input or referenced record.")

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
            building = (
                request.form.get("building")
                if request.method == "POST"
                else request.args.get("building")
            )
            room_number = (
                request.form.get("room_number")
                if request.method == "POST"
                else request.args.get("room_number")
            )

            # Read classroom once for both GET (Load) and POST (Update)
            classroom = None
            if building and room_number:
                cursor.callproc("classroom_read", [building, room_number])
                classroom = cursor.fetchone()
                cursor.nextset()      # Flush cursor buffer from called procedure

            # Validate (building, room_number) once
            if (request.method == "POST" or building or room_number) and not classroom:
                cursor.callproc("all_classrooms_read")
                classrooms = cursor.fetchall()

                building_exists = False
                room_exists = False

                for row in classrooms:
                    if row["building"] == building:
                        building_exists = True
                    if row["room_number"] == room_number:
                        room_exists = True

                if not building_exists and not room_exists:
                    flash(f"Invalid Building '{building}' and Room Number '{room_number}'.")
                elif not building_exists:
                    flash(f"Invalid Building: '{building}'.")
                elif not room_exists:
                    flash(f"Invalid Room Number: '{room_number}'.")
                else:
                    flash(f"Invalid Classroom: Room '{room_number}' does not exist in Building '{building}'.")
                return redirect(url_for("admin_read_all_classrooms"))
            

            if request.method == "POST":
                building = request.form.get("building")
                room_number = request.form.get("room_number")
                capacity = int(request.form.get("capacity", 0))

                try:
                    cursor.callproc("classroom_update",
                        [building, room_number, capacity],
                    )
                    db.commit()


                except pymysql.IntegrityError:
                    db.rollback()
                    flash(f"Database constraint error: Invalid input or referenced record.")

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_classrooms"))

            # "GET" -- Load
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

            # Validate invalid input
            cursor.execute(
                """
                SELECT *
                FROM classroom
                WHERE building = %s
                  AND room_number = %s
                """,
                (building, room_number),
            )
            classroom = cursor.fetchone()
            if not building or not room_number:
                flash("Invalid Classroom: Building and room number are required.")
                return redirect(url_for("admin_read_all_classrooms"))
            elif not classroom:
                flash(f"Invalid Classroom: Room '{room_number}' does not exist in Building '{building}'.")
                return redirect(url_for("admin_read_all_classrooms"))


            ########## ########## ########## ########## ########## ########## #########
            # DB Constraint: Prevent deletion if sections are assigned to this classroom
            cursor.execute(
                """
                SELECT *
                FROM section
                WHERE building = %s
                  AND room_number = %s
                """,
                (building, room_number),
            )
            if cursor.fetchone():
                flash("Cannot delete classroom: sections are currently scheduled in this room.")
                return redirect(url_for("admin_read_all_classrooms"))
            ########## ########## ########## ########## ########## ########## #########
            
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
            cursor.nextset()      # Flush cursor buffer from called procedure

            cursor.execute("SELECT * FROM time_slot")
            time_slots = cursor.fetchall()

        return render_template("admin/crud_section.html",
            sections=sections,
            section=None,
            time_slots=time_slots,
        )
    finally:
        db.close()


def read_section(course_id, sec_number, semester, year):
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.callproc("section_read", [course_id, sec_number, semester, year])
            section = cursor.fetchone()
            cursor.nextset()      # Flush cursor buffer from called procedure

            if not section:
                flash(f"Invalid Section: '{course_id} - {sec_number} ({semester} {year})' does not exist.")
                return redirect(url_for("admin_read_all_sections"))
            
            cursor.callproc("all_sections_read")
            sections = cursor.fetchall()
            cursor.nextset()      # Flush cursor buffer from called procedure

            cursor.execute("SELECT * FROM time_slot")
            time_slots = cursor.fetchall()

        return render_template("admin/crud_section.html",
            sections=sections,
            section=section,
            time_slots=time_slots,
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
            time_slot_id = request.form.get("time_slot_id") or None

            ########## Check duplicate (course_id, sec_number, semester, year) ##########
            cursor.callproc("all_sections_read")
            sections = cursor.fetchall()
            cursor.nextset()      # Flush cursor buffer from called procedure

            for row in sections:
                if (
                    row["course_id"] == course_id
                    and row["sec_number"] == sec_number
                    and row["semester"] == semester
                    and int(row["year"]) == year
                ):
                    flash(f"Section '{course_id} - {sec_number} ({semester} {year})' already exists.")
                    return redirect(url_for("admin_read_all_sections"))
            ########## ########## ########## ########## ########## ########## #########


            try:
                cursor.callproc("section_create",
                    [course_id, sec_number, semester, year,
                     building, room_number, time_slot_id],
                )
                db.commit()


            except pymysql.IntegrityError as e:
                db.rollback()
                if e.args[0] == 1062:
                    flash(f"Duplicate entry: Section already exists.")
                elif e.args[0] == 1452:
                    flash(f"Invalid reference: Course ID, Classroom (Building/Room), or Time Slot does not exist.")
                else:
                    flash(f"Database constraint error: Invalid input or referenced record.")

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
            
            course_id = (
                request.form.get("course_id")
                if request.method == "POST"
                else request.args.get("course_id")
            )
            sec_number = (
                request.form.get("sec_number")
                if request.method == "POST"
                else request.args.get("sec_number")
            )
            semester = (
                request.form.get("semester")
                if request.method == "POST"
                else request.args.get("semester")
            )
            year = (
                request.form.get("year")
                if request.method == "POST"
                else request.args.get("year")
            )

            # Read section once for both GET (Load) and POST (Update)
            section = None
            if course_id and sec_number and semester and year:
                cursor.callproc("section_read", [course_id, sec_number, semester, int(year)])
                section = cursor.fetchone()
                cursor.nextset()      # Flush cursor buffer from called procedure

            # Validate composite PK once
            if (request.method == "POST" or course_id or sec_number or semester or year) and not section:
                flash(f"Invalid Section: '{course_id or ''} - {sec_number or ''} ({semester or ''} {year or ''})' does not exist.")
                return redirect(url_for("admin_read_all_sections"))


            if request.method == "POST":
                #course_id = request.form.get("course_id")
                #sec_number = request.form.get("sec_number")
                #semester = request.form.get("semester")
                #year = int(request.form.get("year", 0))
                building = request.form.get("building") or None
                room_number = request.form.get("room_number") or None
                time_slot_id = request.form.get("time_slot_id") or None


                try:
                    cursor.callproc("section_update",
                        [course_id, sec_number, semester, year,
                         building, room_number, time_slot_id],
                    )
                    db.commit()


                except pymysql.IntegrityError as e:
                    db.rollback()
                    if e.args[0] == 1452:
                        flash(f"Invalid reference: Classroom (Building/Room) or Time Slot does not exist.")
                    else:
                        flash(f"Database constraint error: Invalid input or referenced record.")

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_sections"))

            
            # "GET" -- Load
            cursor.callproc("all_sections_read")
            sections = cursor.fetchall()
            cursor.nextset()      # Flush cursor buffer from called procedure

            cursor.execute("SELECT * FROM time_slot")
            time_slots = cursor.fetchall()

        return render_template("admin/crud_section.html",
            sections=sections,
            section=section,
            time_slots=time_slots,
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

            # Validate section
            if not (course_id and sec_number and semester and year) or not year.isdigit():
                flash("Invalid Section: Course ID, section number, semester, and valid year are required.")
                return redirect(url_for("admin_read_all_sections"))

            cursor.execute(
                """
                SELECT *
                FROM section
                WHERE course_id = %s
                  AND sec_number = %s
                  AND semester = %s
                  AND year = %s
                """,
                (course_id, sec_number, semester, int(year)),
            )
            if not cursor.fetchone():
                flash(f"Invalid Section: Section '{course_id}-{sec_number}' ({semester} {year}) does not exist.")
                return redirect(url_for("admin_read_all_sections"))

            
            ########## ########## ########## ########## ########## ########## #########
            # DB Constraint: Prevent deletion if students are enrolled in or an instructor is assigned to this section
            # student
            cursor.execute(
                """
                SELECT *
                FROM takes
                WHERE course_id = %s
                  AND sec_number = %s
                  AND semester = %s
                  AND year = %s
                  AND status = 'enrolled'
                """,
                (course_id, sec_number, semester, int(year)),
            )
            if cursor.fetchone():
                flash("Cannot delete section: students are currently registered in this section.")
                return redirect(url_for("admin_read_all_sections"))
            
            # instructor
            cursor.execute(
                """
                SELECT *
                FROM teaches
                WHERE course_id = %s
                  AND sec_number = %s
                  AND semester = %s
                  AND year = %s
                """,
                (course_id, sec_number, semester, int(year)),
            )
            if cursor.fetchone():
                flash("Cannot delete section: an instructor is assigned to this section.")
                return redirect(url_for("admin_read_all_sections"))
            ########## ########## ########## ########## ########## ########## #########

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
            cursor.nextset()      # Flush cursor buffer from called procedure

            if not time_slot:
                flash(f"Invalid Time Slot ID: '{time_slot_id}'.")
                return redirect(url_for("admin_read_all_time_slots"))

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

            # Constraints for Time Input
            if start_time and end_time and start_time >= end_time:
                flash(f"Invalid Time: Start time '{start_time}' must be earlier than end time '{end_time}'.")
                return redirect(url_for("admin_read_all_time_slots"))

            ########## Check duplicate time_slot_id ##########
            cursor.execute("SELECT * FROM time_slot")
            time_slots = cursor.fetchall()

            for row in time_slots:
                if row["time_slot_id"] == time_slot_id:
                    flash(f"Time Slot ID '{time_slot_id}' already exists.")
                    return redirect(url_for("admin_read_all_time_slots"))
            ########## ########## ########## ########## ##########


            try:
                cursor.callproc("time_slot_create",
                    [time_slot_id, day, start_time, end_time],
                )
                db.commit()


            except pymysql.IntegrityError as e:
                db.rollback()
                if e.args[0] == 1062:
                    flash(f"Duplicate entry: Time Slot ID already exists.")
                elif e.args[0] in (3819, 4025):
                    flash(f"Invalid Time: Start time must be earlier than end time.")
                else:
                    flash("Database constraint error: Invalid input or referenced record.")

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
            time_slot_id = (
                request.form.get("time_slot_id")
                if request.method == "POST"
                else request.args.get("time_slot_id")
            )

            # Read time_slot once for both GET (Load) and POST (Update)
            time_slot = None
            if time_slot_id:
                cursor.callproc("time_slot_read", [time_slot_id])
                time_slot = cursor.fetchone()
                cursor.nextset()      # Flush cursor buffer from called procedure

            # Validate time_slot_id once
            if (request.method == "POST" or time_slot_id) and not time_slot:
                flash(f"Invalid Time Slot ID: '{time_slot_id}'.")
                return redirect(url_for("admin_read_all_time_slots"))

            
            if request.method == "POST":
                time_slot_id = request.form.get("time_slot_id")
                day = request.form.get("day")
                start_time = request.form.get("start_time")
                end_time = request.form.get("end_time")

                # Constraints for Time Input
                if start_time and end_time and start_time >= end_time:
                    flash(f"Invalid Time: Start time '{start_time}' must be earlier than end time '{end_time}'.")
                    return redirect(url_for("admin_read_all_time_slots"))


                try:
                    cursor.callproc("time_slot_update",
                        [time_slot_id, day, start_time, end_time],
                    )
                    db.commit()


                except pymysql.IntegrityError as e:
                    db.rollback()
                    if e.args[0] in (3819, 4025):
                        flash(f"Invalid Time: Start time must be earlier than end time.")
                    else:
                        flash(f"Database constraint error: Invalid input or referenced record.")

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_read_all_time_slots"))

            # "GET" -- Load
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

            # Validate: Check invalid input
            cursor.execute(
                """
                SELECT *
                FROM time_slot
                WHERE time_slot_id = %s
                """,
                (time_slot_id,),
            )
            if not cursor.fetchone():
                flash("Invalid Time Slot: The specified time slot does not exist.")
                return redirect(url_for("admin_read_all_time_slots"))

            ########## ########## ########## ########## ########## ########## #########
            # DB Constraint: Prevent deletion if sections are using this time slot
            cursor.execute(
                """
                SELECT *
                FROM section
                WHERE time_slot_id = %s
                """,
                (time_slot_id,),
            )
            if cursor.fetchone():
                flash("Cannot delete time slot: sections are currently assigned to this time slot.")
                return redirect(url_for("admin_read_all_time_slots"))
            ########## ########## ########## ########## ########## ########## #########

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
def read_all_instructorToSection():
    db = get_db_connection()

    try:
        with db.cursor() as cursor:
            cursor.execute("SELECT * FROM teaches")
            teaches = cursor.fetchall()

        return render_template("admin/instructorToSection.html",
            teach=None,
            teaches=teaches,
        )

    finally:
        db.close()


def assign_instructorToSection():
    db = get_db_connection()

    try:
        teaches_id = request.form.get("teaches_id")
        course_id = request.form.get("course_id")
        sec_number = request.form.get("sec_number")
        semester = request.form.get("semester")
        year = int(request.form.get("year"))

        with db.cursor() as cursor:
            try:
                cursor.callproc("inst_to_sec_assign",
                                [teaches_id, course_id, sec_number, semester, year],)
                db.commit()


            except pymysql.IntegrityError as e:
                db.rollback()
                if e.args[0] == 1062:
                    flash(f"Duplicate entry: Teaches ID '{teaches_id}' or assignment already exists.")
                elif e.args[0] == 1452:
                    flash(f"Invalid reference: Instructor ID or Section does not exist.")
                else:
                    flash(f"Database constraint error: Invalid input or referenced record.")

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
            teaches_id = (
                request.form.get("teaches_id")
                if request.method == "POST"
                else request.args.get("teaches_id")
            )
            course_id = (
                request.form.get("course_id")
                if request.method == "POST"
                else request.args.get("course_id")
            )
            sec_number = (
                request.form.get("sec_number")
                if request.method == "POST"
                else request.args.get("sec_number")
            )
            semester = (
                request.form.get("semester")
                if request.method == "POST"
                else request.args.get("semester")
            )
            year = (
                request.form.get("year")
                if request.method == "POST"
                else request.args.get("year")
            )


            if request.method == "GET" and (
                teaches_id is not None
                or course_id is not None
                or sec_number is not None
                or semester is not None
                or year is not None
            ):
                if not teaches_id or not course_id or not sec_number or not semester or not year:
                    flash(f"Please enter all 5 fields to load an assignment.")
                    return redirect(url_for("admin_instructor_to_section"))

            teach = None
            if teaches_id and course_id and sec_number and semester and year:
                cursor.execute(
                    """
                    SELECT * FROM teaches
                    WHERE teaches_id = %s
                      AND course_id = %s
                      AND sec_number = %s
                      AND semester = %s
                      AND year = %s
                    """,
                    (teaches_id, course_id, sec_number, semester, int(year)),
                )
                teach = cursor.fetchone()

            if (request.method == "POST"
                or (teaches_id and course_id and sec_number and semester and year)) and not teach:
                flash(
                    f"Invalid assignment: Teaches ID '{teaches_id or ''}' with the specified section does not exist."
                )
                return redirect(url_for("admin_instructor_to_section"))
            
            if request.method == "POST":
                teaches_id_update = request.form.get("teaches_id_update")
                course_id_update = request.form.get("course_id_update")
                sec_number_update = request.form.get("sec_number_update")
                semester_update = request.form.get("semester_update")
                year_update = int(request.form.get("year_update"))

                try:
                    cursor.callproc("inst_to_sec_modify",
                        [
                            teaches_id,
                            course_id,
                            sec_number,
                            semester,
                            int(year),
                            teaches_id_update,
                            course_id_update,
                            sec_number_update,
                            semester_update,
                            year_update,
                        ],
                    )
                    db.commit()


                except pymysql.IntegrityError as e:
                    db.rollback()
                    if e.args[0] == 1062:
                        flash(f"Duplicate entry: This assignment already exists.")
                    elif e.args[0] == 1452:
                        flash(f"Invalid reference: Instructor ID or Section does not exist.")
                    else:
                        flash(f"Database constraint error: Invalid input or referenced record.")

                except Exception:
                    db.rollback()
                    raise

                return redirect(url_for("admin_instructor_to_section")) 

            cursor.execute("SELECT * FROM teaches")
            teaches = cursor.fetchall()

        return render_template("admin/instructorToSection.html", 
                               teach=teach,teaches=teaches)

    finally:
        db.close()


def remove_instructorToSection():
    db = get_db_connection()

    try:
        teaches_id = request.form.get("teaches_id")
        course_id = request.form.get("course_id")
        sec_number = request.form.get("sec_number")
        semester = request.form.get("semester")
        year = request.form.get("year")

        if not teaches_id or not course_id or not sec_number or not semester or not year:
            flash(f"Teaches ID, Course ID, Section Number, Semester, and Year are required.")
            return redirect(url_for("admin_instructor_to_section"))


        with db.cursor() as cursor:
            cursor.execute(
                """
                SELECT * FROM teaches
                WHERE teaches_id = %s
                  AND course_id = %s
                  AND sec_number = %s
                  AND semester = %s
                  AND year = %s
                """,
                (teaches_id, course_id, sec_number, semester, int(year)),
            )

            if not cursor.fetchone():
                flash(
                    f"Invalid assignment: Teaches ID '{teaches_id}' with the specified section does not exist."
                )
                return redirect(url_for("admin_instructor_to_section"))

            ########## ########## ########## ########## ########## ########## #########
            # DB Constraint: Prevent deletion if instructor is assigned
            cursor.execute(
                """
                SELECT * FROM takes
                WHERE course_id = %s
                  AND sec_number = %s
                  AND semester = %s
                  AND year = %s
                  AND status = 'enrolled'
                """,
                (course_id, sec_number, semester, int(year)),
            )
            if cursor.fetchone():
                flash(f"Cannot remove instructor: students are currently enrolled in this section.")
                return redirect(url_for("admin_instructor_to_section"))
            ########## ########## ########## ########## ########## ########## #########
            
            try:
                cursor.callproc(
                    "inst_to_sec_remove",
                    [teaches_id, course_id, sec_number, semester, int(year)],
                )
                db.commit()


            except pymysql.IntegrityError as e:
                db.rollback()
                if e.args[0] == 1451:
                    flash(f"Cannot remove assignment: It is currently referenced by other records.")
                else:
                    flash(f"Database constraint error: Invalid input or referenced record.")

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
                middle_name = (request.form.get("middle_name") or "").strip()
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
