import json
import os

class UserManager:
    def __init__(self, path):
        self.path = path
        if not os.path.exists(path):
            with open(path, "w", encoding="utf-8") as f:
                json.dump({}, f, indent=4, ensure_ascii=False)

    def load(self):
        with open(self.path, "r", encoding="utf-8") as f:
            return json.load(f)

    def save(self, data):
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)

    def get_user(self, nid):
        return self.load().get(nid)

    def add_user(self, nid, name, password, role):
        data = self.load()
        data[nid] = {"name": name, "password": password, "role": role, "courses": []}
        self.save(data)

    def add_course_to_user(self, nid, course):
        data = self.load()
        if course not in data[nid]["courses"]:
            data[nid]["courses"].append(course)
        self.save(data)

    def remove_course_from_user(self, nid, course):
        data = self.load()
        if course in data[nid]["courses"]:
            data[nid]["courses"].remove(course)
        self.save(data)

    def get_users_in_course(self, course):
        data = self.load()
        return [user["name"] for user in data.values() if course in user["courses"]]

    def all_users(self):
        return self.load()
    def edit_user(self, old_nid, new_nid, name, password=None):
        data = self.load()
        if old_nid not in data:
            return False  # کاربر پیدا نشد

        # نگهداری اطلاعات قبلی برای دوره‌ها و نقش
        user_info = data[old_nid]
        role = user_info.get("role", "دانش آموز")
        courses = user_info.get("courses", [])

        # اگر پسورد جدید داده نشده، پسورد قبلی حفظ شود
        if not password:
            password = user_info.get("password", "")

        # اگر NID تغییر کرده، حذف قدیم و اضافه جدید
        if old_nid != new_nid:
            data.pop(old_nid)
        
        data[new_nid] = {
            "name": name,
            "password": password,
            "role": role,
            "courses": courses
        }

        self.save(data)
        return True
