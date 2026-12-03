from flask import Flask, render_template, session
from db.config import configure
from api import auth    # Initialize signup / login / logout
from api import proc_admin


# The compiler cannot find a directory of server/templates/index.html
# without using template_folder="static".
app = Flask(__name__, static_folder="static", template_folder="static")
configure(app)
auth.init_auth(app)

app.add_url_rule("/signup", view_func=auth.signup, methods=["GET", "POST"])
app.add_url_rule("/login", view_func=auth.login, methods=["GET", "POST"])
app.add_url_rule("/logout", view_func=auth.logout)



@app.route("/")
def index():
    return render_template(
        "index.html",
        name=session.get("name"),
        username=session.get("username"),)


@app.route("/admin")
def admin():
    return render_template("admin/admin.html")


# Instructor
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


# Student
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
def admin_update_student(student_id):
    return proc_admin.update_student(student_id)

@app.route("/admin/students/delete", methods=["GET", "POST"])
def admin_delete_student(student_id):
    return proc_admin.delete_student(student_id)


# Course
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


# Department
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


# Classroom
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


# Section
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


# Timeslot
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


# Instructor to Section
@app.route("/admin/instructorToSection")
def admin_instructor_to_section():
    return render_template("admin/instructorToSection.html")

@app.route("/admin/instructorToSection/assign", methods=["POST"])
def admin_assign_instructor_to_section():
    return proc_admin.assign_instructorToSection()

@app.route("/admin/instructorToSection/modify", methods=["GET", "POST"])
def admin_modify_instructor_to_section():
    return proc_admin.modify_instructorToSection()

@app.route("/admin/instructorToSection/remove", methods=["GET"])
def admin_remove_instructor_to_section():
    return proc_admin.remove_instructorToSection()


# Admin - modify personal info
@app.route("/admin/modifyPersonalInfo", methods=["GET", "POST"])
def admin_modify_personal_information():
    return proc_admin.modifyPersonalInformation()



@app.route("/instructor")
def instructor():
    return render_template("instructor/instructor.html")


@app.route("/student")
def student():
    return render_template("student/student.html")


if __name__ == "__main__":
    app.run(debug=True)