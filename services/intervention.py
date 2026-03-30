from db import get_db_connection

def student_intervention_recommendation(student_id):
    connection = get_db_connection()
    cursor = connection.cursor(dictionary=True)

    result = {
        "student_id": student_id,
        "summary": "",
        "performance": {},
        "interventions": [],
        "action_plan": []
    }

    issues_count = 0

    
    marks_query = """
        SELECT s.subject_name,
               m.marks_obtained,
               im.max_marks
        FROM marks m
        JOIN internal_marks im ON m.internal_id = im.id
        JOIN subjects s ON im.subject_id = s.id
        WHERE m.student_id = %s
    """
    cursor.execute(marks_query, (student_id,))
    marks_data = cursor.fetchall()

    weak_subjects = []
    total_percentage = []

    for row in marks_data:
        if row["max_marks"] and row["max_marks"] > 0:
            percent = (row["marks_obtained"] / row["max_marks"]) * 100
            total_percentage.append(percent)

            if percent < 40:
                weak_subjects.append(row["subject_name"])

    avg_marks = sum(total_percentage) / len(total_percentage) if total_percentage else 0

    if weak_subjects:
        issues_count += 1
        for sub in weak_subjects:
            result["interventions"].append({
                "type": "Academic Support",
                "subject": sub,
                "message": f"Student is weak in {sub}. Provide remedial classes and extra study materials."
            })
            result["action_plan"].append(f"Provide remedial support for {sub}")

    
    attendance_query = """
        SELECT 
            COUNT(*) AS total_days,
            SUM(CASE WHEN am.status = 'present' THEN 1 ELSE 0 END) AS present_days
        FROM attendance_marked am
        WHERE am.student_id = %s
    """
    cursor.execute(attendance_query, (student_id,))
    attendance = cursor.fetchone()

    attendance_percent = 0

    if attendance and attendance["total_days"] > 0:
        attendance_percent = (attendance["present_days"] / attendance["total_days"]) * 100

        if attendance_percent < 60:
            issues_count += 1
            result["interventions"].append({
                "type": "Attendance Intervention",
                "message": "Low attendance detected. Arrange parent meeting and monitor student regularly."
            })
            result["action_plan"].append("Monitor attendance daily and inform parents")

    
    homework_query = """
        SELECT 
            COUNT(*) AS total_homework,
            SUM(CASE 
                WHEN ha.remarks != 'pending' THEN 1 
                ELSE 0 
            END) AS completed_homework
        FROM homework_assignments ha
        WHERE ha.student_id = %s
    """
    cursor.execute(homework_query, (student_id,))
    homework = cursor.fetchone()

    homework_percent = 0

    if homework and homework["total_homework"] > 0:
        homework_percent = (homework["completed_homework"] / homework["total_homework"]) * 100

        if homework_percent < 60:
            issues_count += 1
            result["interventions"].append({
                "type": "Homework Support",
                "message": "Homework completion is low. Give practice tasks and monitor daily."
            })
            result["action_plan"].append("Assign weekly homework tracking")

    
    result["performance"] = {
        "marks_average": round(avg_marks, 2),
        "attendance_percent": round(attendance_percent, 2),
        "homework_completion_percent": round(homework_percent, 2)
    }

    
    if issues_count == 0:
        result["summary"] = "Student is performing well."
    elif issues_count == 1:
        result["summary"] = "Student needs improvement in one area."
    else:
        result["summary"] = "Student needs immediate attention in multiple areas."

    cursor.close()
    connection.close()

    return result