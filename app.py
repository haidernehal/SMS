import streamlit as st
import uuid
from datetime import datetime
import pandas as pd

from Services.manager import StudentManager, DATE_FORMAT
from Model.Student import Student


# Utility functions
def validate_input(name, age, gender, grade, gpa, date):
    if len(name.strip()) < 2:
        return False, "Name must be at least 2 characters."

    if not (10 <= age <= 100):
        return False, "Age must be between 10 and 100."

    if gender not in ("Male", "Female", "Other"):
        return False, "Invalid gender."

    if not (0.0 <= gpa <= 4.0):
        return False, "GPA must be between 0.0 and 4.0."

    try:
        datetime.strptime(date, DATE_FORMAT)
    except:
        return False, "Date must be YYYY-MM-DD."

    return True, None


def df_from_students(students):
    if not students:
        return pd.DataFrame()
    df = pd.DataFrame([s.to_dict() for s in students])
    df["performance"] = df["gpa"].apply(lambda g: StudentManager.performance_label(float(g)))
    df["enrollment_date"] = pd.to_datetime(df["enrollment_date"]).dt.date
    return df


# Streamlit UI
def main():
    st.set_page_config(page_title="Student Management System", layout="wide")
    st.title("Student Management System — Modular OOP + Streamlit")

    manager = StudentManager()

    menu = st.sidebar.radio(
        "Menu",
        ["Dashboard", "Add Student", "Update Student", "Delete Student", "Export CSV"]
    )

    # Dashboard
    if menu == "Dashboard":
        st.header("All Students")

        search_name = st.text_input("Search name")
        age_range = st.slider("Age Range", 10, 100, (15, 25))
        grade_filter = st.selectbox("Grade", ["", "A", "B", "C", "D", "F"])
        performance_filter = st.selectbox("Performance", ["", "Excellent", "Good", "Average", "Poor"])

        if st.button("Apply Filters"):
            filtered = manager.search_students(
                name=search_name if search_name else None,
                age_range=age_range,
                grade=grade_filter if grade_filter else None,
                performance=performance_filter if performance_filter else None
            )
            df = df_from_students(filtered)
        else:
            df = df_from_students(manager.list_students())

        st.dataframe(df)

    # Add Student
    if menu == "Add Student":
        st.header("Add New Student")

        with st.form("add_form", clear_on_submit=True):
            name = st.text_input("Name")
            age = st.number_input("Age", 10, 100)
            gender = st.selectbox("Gender", ["Male", "Female", "Other"])
            grade = st.text_input("Grade")
            gpa = st.number_input("GPA", 0.0, 4.0, step=0.01)
            date = st.date_input("Enrollment Date").strftime(DATE_FORMAT)
            remarks = st.text_area("Remarks")
            submit = st.form_submit_button("Submit")

        if submit:
            valid, msg = validate_input(name, age, gender, grade, gpa, date)
            if not valid:
                st.error(msg)
            else:
                student = Student(
                    id=str(uuid.uuid4()),
                    name=name,
                    age=age,
                    gender=gender,
                    grade=grade.upper(),
                    gpa=gpa,
                    enrollment_date=date,
                    remarks=remarks
                )
                manager.add_student(student)
                st.success("Student added successfully.")

    # Update Student
    if menu == "Update Student":
        st.header("Update Student")

        students = manager.list_students()
        if students:
            choices = {f"{s.name} ({s.id})": s.id for s in students}
            selected_id = st.selectbox("Choose Student", list(choices.keys()))
            student = manager.get_student(choices[selected_id])

            if student:
                with st.form("update_form"):
                    name = st.text_input("Name", value=student.name)
                    age = st.number_input("Age", 10, 100, value=student.age)
                    gender = st.selectbox("Gender", ["Male", "Female", "Other"], index=["Male","Female","Other"].index(student.gender))
                    grade = st.text_input("Grade", value=student.grade)
                    gpa = st.number_input("GPA", 0.0, 4.0, value=student.gpa)
                    date = st.date_input("Enrollment Date", value=datetime.strptime(student.enrollment_date, DATE_FORMAT)).strftime(DATE_FORMAT)
                    remarks = st.text_area("Remarks", value=student.remarks)
                    update = st.form_submit_button("Update")

                if update:
                    valid, msg = validate_input(name, age, gender, grade, gpa, date)
                    if not valid:
                        st.error(msg)
                    else:
                        manager.update_student(
                            student.id,
                            {
                                "name": name,
                                "age": age,
                                "gender": gender,
                                "grade": grade.upper(),
                                "gpa": gpa,
                                "enrollment_date": date,
                                "remarks": remarks,
                            },
                        )
                        st.success("Student updated successfully.")

    # Delete Student
    if menu == "Delete Student":
        st.header("Delete Student")

        students = manager.list_students()
        if students:
            df = df_from_students(students)
            st.dataframe(df)

            ids = st.multiselect("Select student IDs to delete", df["id"].tolist())
            if st.button("Delete Selected"):
                count = manager.delete_students_bulk(ids)
                st.success(f"{count} student(s) deleted.")

    # Export CSV
    if menu == "Export CSV":
        students = manager.list_students()
        df = df_from_students(students)

        st.download_button(
            label="Download CSV",
            data=df.to_csv(index=False).encode(),
            file_name="students_export.csv",
            mime="text/csv"
        )

        st.dataframe(df)


if __name__ == "__main__":
    main()
