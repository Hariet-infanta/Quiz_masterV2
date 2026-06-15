from celery_app import celery
from flask_mail import Message
from app import create_app
from datetime import datetime, timedelta
from extensions import mail, db
from models import User, QuizAttempt
from flask import render_template
import os

app = create_app()

@celery.task
def send_monthly_report():
    app = create_app()
    with app.app_context():
        from flask import render_template_string
        from jinja2 import Template
        import os

        
        template_path = os.path.join(os.path.dirname(__file__), "templates", "monthlyrepo.html")
        with open(template_path, "r", encoding="utf-8") as f:
            template_content = f.read()
        template = Template(template_content)

        users = User.query.all()
        start_date = datetime.utcnow().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end_date = datetime.utcnow()

        for user in users:
            attempts = QuizAttempt.query.filter(
                QuizAttempt.user_id == user.id,
                QuizAttempt.time_stamp_of_attempt >= start_date,
                QuizAttempt.time_stamp_of_attempt <= end_date
            ).all()

            if not attempts:
                continue

            total_quizzes = len(attempts)
            total_score = sum(a.total_scored for a in attempts if a.total_scored)
            avg_score = total_score / total_quizzes if total_quizzes else 0

            details = []
            for a in attempts:
                details.append({
                    "quiz_name": a.quiz.name,
                    "score": a.total_scored,
                    "time": a.time_taken,
                    "date": a.time_stamp_of_attempt.strftime("%Y-%m-%d %H:%M")
                })

            # Render the HTML email with template
            html = template.render(
                name=user.full_name,
                total_quizzes=total_quizzes,
                avg_score=round(avg_score, 2),
                quiz_details=details
            )

            # Send the email
            msg = Message(
                subject="📊 Your Monthly Quiz Activity Report",
                recipients=[user.email],
                html=html
            )
            mail.send(msg)

@celery.task
def export_user_quiz_report(user_id):
    from io import StringIO
    import csv
    from flask_mail import Message
    from models import User, QuizAttempt

    app = create_app()
    with app.app_context():
        user = User.query.get(user_id)
        if not user:
            return

        attempts = QuizAttempt.query.filter_by(user_id=user.id).all()
        if not attempts:
            return

        # Prepare CSV in-memory
        csv_file = StringIO()
        writer = csv.writer(csv_file)
        writer.writerow(["Quiz ID", "Chapter ID", "Date of Quiz", "Score", "Correct", "Wrong", "Time Taken"])

        for a in attempts:
            writer.writerow([
                a.quiz_id,
                a.quiz.chapter_id if a.quiz else "N/A",
                a.time_stamp_of_attempt.strftime("%Y-%m-%d %H:%M"),
                a.total_scored,
                a.correct_answers,
                a.wrong_answers,
                a.time_taken
            ])

        csv_file.seek(0)
        msg = Message(
            subject="📤 Your Quiz Report CSV",
            recipients=[user.email],
            body=f"Hi {user.full_name},\n\nPlease find attached your quiz report in CSV format.\n\n– QuizMaster Team"
        )
        msg.attach("quiz_report.csv", "text/csv", csv_file.getvalue())
        mail.send(msg)
@celery.task
def send_reminder_email(to_email, subject, body):
    with app.app_context():
        msg = Message(subject=subject, recipients=[to_email], body=body)
        mail.send(msg)
