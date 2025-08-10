from flask import Flask,render_template,request,redirect,session
import os
import json
from models.users_manager import UserManager
from models.courses_manager import CourseManager
app = Flask(__name__)
app.secret_key = 'my_key'

user_manager = UserManager("database/users.json")
course_manager = CourseManager("database/courses.json")

def time_conflict(first:list , second:list):
    conflict = False
    start1 , start2 , end1 = None, None ,None
    for day in first:
        for day2 in second:
            if day['day'] == day2['day']:
                if int(day['start'].split(':')[0])<int(day2['start'].split(':')[0]):
                    print(day['start'].split(':')[0])
                    start1 = day['start']
                    start2 = day2['start']
                    end1 = day['end']
                elif int(day['start'].split(':')[0])>int(day2['start'].split(':')[0]):
                    print(day['start'].split(':')[0])
                    start1 = day2['start']
                    start2 = day['start']
                    end1 = day2['end']
                else:
                    if int(day['start'].split(':')[1])<=int(day2['start'].split(':')[1]):
                        start1 = day['start']
                        start2 = day2['start']
                        end1 = day['end']
                    else:
                        start1 = day2['start']
                        start2 = day['start']
                        end1 = day2['end']
                
                space_time = (int(start2.split(':')[0])*60 + int(start2.split(':')[1])) - (int(start1.split(':')[0])*60 + int(start1.split(':')[1]) )
                class_time = (int(end1.split(':')[0])*60 + int(end1.split(':')[1]) )- (int(start1.split(':')[0])*60 + int(start1.split(':')[1]) )
                if class_time>space_time:
                    conflict = True
                    return conflict 
    return conflict

     
@app.route('/')
def home():
    return redirect('/login')
@app.route('/login' ,methods = ['GET','POST'])
def login():
    if request.method == "POST":
        nid = request.form["nid"]
        password = request.form["password"]

        user = user_manager.get_user(nid)
        if user and user["password"] == password:
            session["nid"] = nid
            if user["role"] == "مدیر":
                return render_template("admin_dashboard.html", courses=course_manager.list_courses())
            else:
                return redirect("/dashboard")
        return "نام کاربری یا رمز اشتباه است!"
    return render_template("login.html")
@app.route('/signup' , methods = ['POST' , 'GET'])
def signup():
    if request.method == "POST":
        name = request.form["name"]
        nid = request.form["nid"]
        pas = request.form["password"]
        conf = request.form["confirm_password"]

        if pas != conf:
            return "رمز و تکرار آن برابر نیست!"

        user_manager.add_user(nid, name, pas, "دانش آموز")
        session["nid"] = nid
        return render_template("registered.html", user_name=name)
    return render_template("signup.html")
    
@app.route('/dashboard')
def dashboard():
    nid = session.get("nid")
    if not nid:
        return redirect("/login")

    user = user_manager.get_user(nid)
    courses = course_manager.list_courses()

    if user["role"] == "دانش آموز":
        return render_template("dashboard.html", user_name=user["name"], courses=courses)
    return render_template("admin_dashboard.html", courses=courses)
@app.route('/edit-profile', methods=['GET', 'POST'])
def edit():
    if 'nid' not in session:
        return redirect('/login')

    old_nid = session['nid']
    user_data = user_manager.get_user(old_nid)  # دیکشنری با keys: name, password, role, courses

    if request.method == 'POST':
        new_nid = request.form['nid']  # چون تو فرم readonly هست معمولا تغییر نمی‌کنه
        name = request.form['name']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        # چک پسورد (اگر خالی بود یعنی تغییر نمی‌خوایم)
        if password != confirm_password:
            return "پسوردها مطابقت ندارند", 400

        # اگر پسورد خالی بود، پس از پسورد قبلی استفاده می‌کنیم
        if not password:
            password = user_data['password']

        # تغییر کاربر در UserManager
        user_manager.edit_user(old_nid, new_nid, name, password)

        # اگر nid تغییر کرده بود، سشن رو به روز کنیم
        if old_nid != new_nid:
            session.pop('nid')
            session['nid'] = new_nid

        return redirect('/dashboard')

    # برای GET، داده‌ها را به قالب می‌فرستیم
    user = {
        'nid': old_nid,
        'name': user_data['name']
        # پسورد را معمولاً نمایش نمی‌دهیم تو فرم (ایمنی)
    }

    return render_template('edit.html', user=user)
@app.route('/logout')
def logout():
    if session['nid']:
        del session['nid']
    return redirect ('/login')
@app.route('/courses/')
def courses():
    return redirect('/dashboard')
@app.route('/courses/<string:name>')
def details(name):
    course = course_manager.get_course(name)
    if not course:
        return "دوره یافت نشد!", 404

    registered_users = user_manager.get_users_in_course(name)
    user = user_manager.get_user(session["nid"])

    return render_template("courses.html", course_name=name, course=course, user_role=user["role"],
                           registered_users=registered_users)
@app.route('/register/<string:name>' , methods = ['POST'])
def enroll(name):
    nid = session.get("nid")
    if not nid:
        return redirect("/login")

    user = user_manager.get_user(nid)
    conflict = course_manager.check_conflict(user["courses"], name)
    if conflict:
        return render_template("conflict.html", new_course=name, conflicts=conflict)

    success = course_manager.enroll_user(nid, name)
    if success:
        user_manager.add_course_to_user(nid, name)
        return render_template("course_added.html", course_name=name)
    return render_template("already_added.html", course_name=name)
@app.route('/dashboard/mycourses')
def mycourses():
    nid = session.get("nid")
    if not nid:
        return redirect("/login")

    user = user_manager.get_user(nid)
    my_courses = course_manager.get_user_courses(user["courses"])
    return render_template("mycourses.html", my_courses=my_courses)

@app.route('/unregister/<string:name>' ,methods = ['POST'])
def unregister(name):

    nid = session.get("nid")
    if not nid:
        return redirect("/login")

    user_manager.remove_course_from_user(nid, name)
    course_manager.remove_user_from_course(name)
    return redirect("/dashboard/mycourses")

@app.route('/add-course', methods = ['POST','GET'])
def add_course():
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        start_date = request.form["start_date"]
        capacity = int(request.form["capacity"])
        prerequisites = request.form["prerequisites"].split(",")
        instructor = request.form['instructor']

        schedule = []
        for i in range(3):
            day = request.form.get(f"day_{i}")
            start = request.form.get(f"start_{i}")
            end = request.form.get(f"end_{i}")
            if start and end:
                schedule.append({"day": day, "start": start, "end": end})

        image = request.files["image"]
        image_path = os.path.join("static/images", image.filename)
        image.save(image_path)

        course_manager.add_course(title, "../" + image_path, description, prerequisites, capacity, schedule, start_date,instructor)
        return redirect("/dashboard")
    return render_template("add_course.html")

@app.route('/delete-course/<string:name>')
def delete_cousre(name):
    success = course_manager.delete_course(name)
    if success:
        return f'Course "{name}" deleted successfully.'
    else:
        return f'Course "{name}" not found.', 404
@app.route('/dashboard/users')
def all_users():
    nid = session.get("nid")
    if not nid:
        return redirect("/login")

    user = user_manager.get_user(nid)
    if user["role"] == "مدیر":
        return render_template("users.html", users=user_manager.all_users())
    return redirect("/login")