import json
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI(title="Student Management System")


class Student(BaseModel):
    id: int = Field(gt=0)                  # must be a positive number
    name: str = Field(min_length=1)        # must not be empty
    age: int = Field(gt=17)                # must be greater than 17
    course: str = Field(min_length=1)      # must not be empty
    # simple email check: something@something.something
    email: str = Field(pattern=r"^[\w\.-]+@[\w\.-]+\.\w+$")


@app.get("/")
def home():
    return {"message": "Student Management API is running. Visit /docs"}

DATA_FILE = "students.json"


def load_data():
    """Read the list of students from the file. No file yet = empty list."""
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r") as f:
        return json.load(f)


def save_data(data):
    """Write the whole list of students back to the file."""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def find_index(data, student_id):
    """Return the position of the student in the list, or None if not found."""
    for i in range(len(data)):
        if data[i]["id"] == student_id:
            return i
    return None

def check_student(data, student, student_id):
    """Extra checks that Field() can't do. Raises 400 if something is wrong."""
    if student.name.strip() == "":
        raise HTTPException(status_code=400, detail="Name cannot be blank")
    if student.course.strip() == "":
        raise HTTPException(status_code=400, detail="Course cannot be blank")

    for s in data:
        if s["email"].lower() == student.email.lower() and s["id"] != student_id:
            raise HTTPException(status_code=400, detail="Email already registered")


#add student(POST/student)
@app.post("/students", status_code=201)
def add_student(student: Student):
    data = load_data()

    if find_index(data, student.id) is not None:
        raise HTTPException(status_code=400, detail="Student with this ID already exists")
    check_student(data, student, student.id) 
    data.append(student.model_dump())
    save_data(data)
    return {"message": "Student added successfully", "student": student}

#get all students(Get/students)
@app.get("/students")
def get_all_students(
    course: str = "",
    min_age: int = 0,
    max_age: int = 150,
    skip: int = 0,
    limit: int = 100,
):
    if skip < 0 or limit < 1:
        raise HTTPException(status_code=400, detail="skip must be >= 0 and limit must be >= 1")

    data = load_data()
    result = []
    for s in data:
        if course != "" and s["course"].lower() != course.lower():
            continue
        if s["age"] < min_age or s["age"] > max_age:
            continue
        result.append(s)

    return result[skip : skip + limit]



#Get Student by ID (GET /students/{student_id})
@app.get("/students/stats")
def get_stats():
    data = load_data()
    total = len(data)

    # count students per course: {"AI": 3, "Data Science": 2}
    course_counts = {}
    for s in data:
        if s["course"] in course_counts:
            course_counts[s["course"]] += 1
        else:
            course_counts[s["course"]] = 1

    # average age (avoid dividing by zero when there are no students)
    if total == 0:
        average_age = 0
    else:
        total_age = 0
        for s in data:
            total_age += s["age"]
        average_age = round(total_age / total, 2)

    return {
        "total_students": total,
        "average_age": average_age,
        "students_per_course": course_counts,
    }

@app.get("/students/search")
def search_students(name: str):
    if name.strip() == "":
        raise HTTPException(status_code=400, detail="Please give a name to search for")

    data = load_data()
    result = []
    for s in data:
        if name.lower() in s["name"].lower():
            result.append(s)
    return result

@app.get("/students/{student_id}")
def get_student(student_id: int):
    data = load_data()
    index = find_index(data, student_id)
    if index is None:
        raise HTTPException(status_code=404, detail="Student not found")
    return data[index]

#Update Student (PUT /students/{student_id})
@app.put("/students/{student_id}")
def update_student(student_id: int, student: Student):
    data = load_data()
    index = find_index(data, student_id)
    if index is None:
        raise HTTPException(status_code=404, detail="Student not found")
    check_student(data, student, student_id)      # ← new line


    updated = student.model_dump()
    updated["id"] = student_id      # the ID in the URL wins; the body can't change it
    data[index] = updated
    save_data(data)
    return {"message": "Student updated successfully", "student": updated}

#Delete Student (DELETE /students/{student_id})
@app.delete("/students/{student_id}")
def delete_student(student_id: int):
    data = load_data()
    index = find_index(data, student_id)
    if index is None:
        raise HTTPException(status_code=404, detail="Student not found")

    data.pop(index)
    save_data(data)
    return {"message": "Student deleted successfully"}

#Delete all students (DELETE /students)
@app.delete("/students")
def delete_all_students():
    data = load_data()
    count = len(data)
    save_data([])
    return {"message": f"Deleted {count} students"}

