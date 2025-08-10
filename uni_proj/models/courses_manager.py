import json
import os

class CourseManager:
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

    def list_courses(self):
        return [{"name": k, **v} for k, v in self.load().items()]

    def get_course(self, name):
        return self.load().get(name)

    def add_course(self, title, image, description, prerequisites, capacity, schedule, start_date,instructor):
        data = self.load()
        data[title] = {
            "image": image,
            "description": description,
            "prerequisites": prerequisites,
            "capacity": capacity,
            "remaining": capacity,
            "schedule": schedule,
            "start_date": start_date,
            "instructor":instructor
        }
        self.save(data)

    def enroll_user(self, nid, course):
        data = self.load()
        if data[course]["remaining"] > 0:
            data[course]["remaining"] -= 1
            self.save(data)
            return True
        return False

    def remove_user_from_course(self, course):
        data = self.load()
        data[course]["remaining"] += 1
        self.save(data)

    def get_user_courses(self, user_courses):
        data = self.load()
        return [{"name": name, "start_date": data[name]["start_date"]} for name in user_courses]

    def check_conflict(self, user_courses, new_course):
        data = self.load()
        new_schedule = data[new_course]["schedule"]
        conflicts = []
        for course in user_courses:
            for ns in new_schedule:
                for s in data[course]["schedule"]:
                    if ns["day"] == s["day"] and not (
                        ns["end"] <= s["start"] or ns["start"] >= s["end"]
                    ):
                        conflicts.append(course)
        return conflicts
    def delete_course(self, course_name):
        data = self.load()
        if course_name in data:
            data.pop(course_name)
            self.save(data)
            return True
        else:
            return False