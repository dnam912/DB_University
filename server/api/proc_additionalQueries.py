from flask import flash, render_template, redirect, url_for, request, session
import pymysql
from db.connection import get_db_connection


# Functionalities for Instructor


def give_avgGrade_students_by_dept():
    db = get_db_connection()

    try:
        selected_dept_id = request.args.get("dept_id")
        grade = None

        with db.cursor() as cursor:
            cursor.execute(
                """
                SELECT *
                FROM department
                ORDER BY dept_id
                """
            )
            departments = cursor.fetchall()

            if selected_dept_id:
                try:
                    cursor.callproc("avg_grade_students_by_department", [selected_dept_id])
                    grade = cursor.fetchone()

                except pymysql.Error:
                    flash(f"Database constraint error: Invalid input or referenced record.")

        return render_template(
            "admin/additionalQueries/aveGrade_students_department.html",
            departments=departments,
            selected_dept_id=selected_dept_id,
            grade=grade,
        )

    finally:
        db.close()



def give_avgGrade_class_semesters():
    db = get_db_connection()

    try:
        selected_course_id = request.args.get("course_id")
        from_semester = request.args.get("from_semester")
        to_semester = request.args.get("to_semester")
        grade = None

        semester_order = {
            "Spring": 1,
            "Summer": 2,
            "Fall": 3,
        }

        with db.cursor() as cursor:
            cursor.execute(
                """
                SELECT course_id, title
                FROM course
                ORDER BY course_id
                """
            )
            courses = cursor.fetchall()

            cursor.execute(
                """
                SELECT semester, year
                FROM section
                GROUP BY semester, year
                ORDER BY year
                """
            )
            semesters = cursor.fetchall()

            if selected_course_id and from_semester and to_semester:
                from_sem, from_year = from_semester.split()
                to_sem, to_year = to_semester.split()

                try:
                    cursor.callproc(
                        "avg_grade_class_on_semesters",
                        [
                            selected_course_id,
                            semester_order[from_sem],
                            semester_order[to_sem],
                            int(from_year),
                            int(to_year),
                        ],
                    )
                    grade = cursor.fetchone()

                except pymysql.Error:
                    flash(f"Database constraint error: Invalid input or referenced record.")

        return render_template(
            "admin/additionalQueries/aveGrade_class_semesters.html",
            courses=courses,
            semesters=semesters,
            selected_course_id=selected_course_id,
            from_semester=from_semester,
            to_semester=to_semester,
            grade=grade,
        )

    finally:
        db.close()



def show_best_worst_classes_semester():
    db = get_db_connection()

    try:
        selected_semester = request.args.get("semester")
        classes = None

        with db.cursor() as cursor:
            cursor.execute(
                """
                SELECT semester, year
                FROM section
                GROUP BY semester, year
                ORDER BY year
                """
            )
            semesters = cursor.fetchall()

            if selected_semester:
                semester, year = selected_semester.split()
                try:
                    cursor.callproc("best_worst_classes_semester", [semester, int(year)],)
                    classes = cursor.fetchall()

                except pymysql.Error:
                    flash(f"Database constraint error: Invalid input or referenced record.")

        return render_template(
            "admin/additionalQueries/best_worst_classes_semester.html",
            semesters=semesters,
            selected_semester=selected_semester,
            classes=classes,
        )

    finally:
        db.close()



def show_total_students_by_dept():
    db = get_db_connection()

    try:
        selected_dept_id = request.args.get("dept_id")
        result = None

        with db.cursor() as cursor:
            cursor.execute("SELECT dept_id, dept_name FROM department ORDER BY dept_name")
            departments = cursor.fetchall()

            if selected_dept_id:
                try:
                    cursor.callproc("totalNum_students_by_department", [selected_dept_id])
                    result = cursor.fetchone()

                except pymysql.Error:
                    flash(f"Database constraint error: Invalid input or referenced record.")

        return render_template(
            "admin/additionalQueries/totalNum_students_department.html",
            departments=departments,
            selected_dept_id=selected_dept_id,
            result=result,
        )

    finally:
        db.close()


def show_current_students_by_dept():
    db = get_db_connection()

    try:
        selected_dept_id = request.args.get("dept_id")
        result = None

        with db.cursor() as cursor:
            cursor.execute(
                """
                SELECT dept_id, dept_name
                FROM department
                ORDER BY dept_name
                """
            )
            departments = cursor.fetchall()

            if selected_dept_id:
                try:
                    cursor.callproc("totalNum_students_currentlyEnrolled", [selected_dept_id])
                    result = cursor.fetchone()

                except pymysql.Error:
                    flash(f"Database constraint error: Invalid input or referenced record.")

        return render_template(
            "admin/additionalQueries/totalNum_students_currentlyEnrolled.html",
            departments=departments,
            selected_dept_id=selected_dept_id,
            result=result,
        )

    finally:
        db.close()