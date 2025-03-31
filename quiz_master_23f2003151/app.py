from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date  # Ensure `date` is imported
import os
import matplotlib.pyplot as plt
import io
import base64
import re  # Add this import for regular expressions

app = Flask(__name__, template_folder='template')  # Correctly initialize the Flask app
app.secret_key = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///quiz_master2.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Database Models
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    fullname = db.Column(db.String(100), nullable=False)
    qualification = db.Column(db.String(100), nullable=False)
    dob = db.Column(db.Date, nullable=False)

class Subject(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)

class Chapter(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    subject_id = db.Column(db.Integer, db.ForeignKey('subject.id'), nullable=False)

class Quiz(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, db.ForeignKey('chapter.id'), nullable=False)
    date_of_quiz = db.Column(db.Date, nullable=False)
    time_duration = db.Column(db.String(5), nullable=False)  # Duration stored as "HH:MM"
    remarks = db.Column(db.Text, nullable=True)

    def get_duration_in_hours_minutes(self):
        hours, minutes = map(int, self.time_duration.split(':'))
        return f"{hours} hour(s) and {minutes} minute(s)"

class Question(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    question_statement = db.Column(db.Text, nullable=False)
    option1 = db.Column(db.String(100), nullable=False)
    option2 = db.Column(db.String(100), nullable=False)
    option3 = db.Column(db.String(100), nullable=False)
    option4 = db.Column(db.String(100), nullable=False)
    correct_option = db.Column(db.Integer, nullable=False)

class Score(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    quiz_id = db.Column(db.Integer, db.ForeignKey('quiz.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    time_stamp_of_attempt = db.Column(db.DateTime, default=datetime.utcnow)
    total_scored = db.Column(db.Integer, nullable=False)

# Initialize the database
initialized = False

@app.before_request
def initialize_database():
    global initialized
    if not initialized:
        db.create_all()
        # Add default admin account
        if not User.query.filter_by(username='admin').first():
            admin = User(username='admin', password='admin', fullname='Admin', qualification='Admin', dob=datetime(2000, 1, 1))
            db.session.add(admin)
            db.session.commit()
        initialized = True

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()  # Fetch user by username
        if user and user.password == password:  # Validate password
            session['user_id'] = user.id
            session['username'] = user.username
            if user.username == 'admin':  # Check if the user is an admin
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('user_dashboard'))  # Redirect to user dashboard for normal users
        flash('Invalid username or password')  # Show error message for invalid login
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        fullname = request.form['fullname']
        qualification = request.form['qualification']
        dob = request.form['dob']
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
        else:
            user = User(username=username, password=password, fullname=fullname, qualification=qualification, dob=datetime.strptime(dob, '%Y-%m-%d'))
            db.session.add(user)
            db.session.commit()
            flash('Registration successful')
            return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'username' in session and session['username'] == 'admin':
        subjects = Subject.query.all()
        chapters = Chapter.query.all()
        return render_template('admin_dash.html', subjects=subjects, chapters=chapters)
    return redirect(url_for('login'))

@app.route('/user_dashboard')
def user_dashboard():
    if 'username' in session and session['username'] != 'admin':
        # Fetch quizzes and their associated chapters
        quizzes = db.session.query(Quiz, Chapter).join(Chapter, Quiz.chapter_id == Chapter.id).all()
        return render_template('user_dash.html', quizzes=quizzes)  # Render user dashboard
    return redirect(url_for('login'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

@app.route('/add_subject', methods=['GET', 'POST'])
def add_subject():
    if 'username' in session and session['username'] == 'admin':
        if request.method == 'POST':
            name = request.form['name']
            description = request.form['description']
            subject = Subject(name=name, description=description)
            db.session.add(subject)
            db.session.commit()
            flash('Subject added successfully')
            return redirect(url_for('subject_management'))
        return render_template('add_subject.html')
    return redirect(url_for('login'))

@app.route('/edit_subject/<int:subject_id>', methods=['GET', 'POST'])
def edit_subject(subject_id):
    if 'username' in session and session['username'] == 'admin':
        subject = Subject.query.get(subject_id)
        if not subject:
            flash('Subject not found')
            return redirect(url_for('subject_management'))
        if request.method == 'POST':
            subject.name = request.form['name']
            subject.description = request.form['description']
            db.session.commit()
            flash('Subject updated successfully')
            return redirect(url_for('subject_management'))
        return render_template('add_subject.html', subject=subject)
    return redirect(url_for('login'))

@app.route('/delete_subject/<int:subject_id>')
def delete_subject(subject_id):
    if 'username' in session and session['username'] == 'admin':
        subject = Subject.query.get(subject_id)
        db.session.delete(subject)
        db.session.commit()
        flash('Subject deleted successfully')
        return redirect(url_for('subject_management'))
    return redirect(url_for('login'))

@app.route('/add_chapter', methods=['GET', 'POST'])
def add_chapter():
    if 'username' in session and session['username'] == 'admin':
        if request.method == 'POST':
            name = request.form['name']
            description = request.form['description']
            subject_id = request.form['subject_id']
            chapter = Chapter(name=name, description=description, subject_id=subject_id)
            db.session.add(chapter)
            db.session.commit()
            flash('Chapter added successfully')
            return redirect(url_for('chapter_management'))
        subjects = Subject.query.all()
        return render_template('add_chapter.html', subjects=subjects)
    return redirect(url_for('login'))

@app.route('/edit_chapter/<int:chapter_id>', methods=['GET', 'POST'])
def edit_chapter(chapter_id):
    if 'username' in session and session['username'] == 'admin':
        chapter = Chapter.query.get(chapter_id)
        if not chapter:
            flash('Chapter not found')
            return redirect(url_for('chapter_management'))
        if request.method == 'POST':
            chapter.name = request.form['name']
            chapter.description = request.form['description']
            chapter.subject_id = request.form['subject_id']
            db.session.commit()
            flash('Chapter updated successfully')
            return redirect(url_for('chapter_management'))
        subjects = Subject.query.all()
        return render_template('add_chapter.html', chapter=chapter, subjects=subjects)
    return redirect(url_for('login'))

@app.route('/delete_chapter/<int:chapter_id>')
def delete_chapter(chapter_id):
    if 'username' in session and session['username'] == 'admin':
        chapter = Chapter.query.get(chapter_id)
        db.session.delete(chapter)
        db.session.commit()
        flash('Chapter deleted successfully')
        return redirect(url_for('chapter_management'))
    return redirect(url_for('login'))

# 


@app.route('/add_quiz', methods=['GET', 'POST'])
def add_quiz():
    if 'username' in session and session['username'] == 'admin':
        if request.method == 'POST':
            chapter_id = request.form.get('chapter_id')
            if not chapter_id:
                flash('Chapter is required')
                return redirect(url_for('add_quiz'))

            try:
                date_of_quiz = datetime.strptime(request.form['date_of_quiz'], '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid date format')
                return redirect(url_for('add_quiz'))

            time_duration = request.form['time_duration']
            
            # Validate duration format (HH:MM)
            if not re.match(r"^([0-9]{1,2}):([0-5][0-9])$", time_duration):
                flash('Invalid duration format. Use HH:MM (e.g., 02:30 for 2 hours 30 minutes).')
                return redirect(url_for('add_quiz'))

            remarks = request.form['remarks']
            quiz = Quiz(chapter_id=chapter_id, date_of_quiz=date_of_quiz, time_duration=time_duration, remarks=remarks)
            db.session.add(quiz)
            db.session.commit()
            flash('Quiz added successfully')
            return redirect(url_for('quiz_management'))

        chapters = Chapter.query.all()
        return render_template('add_quiz.html', chapters=chapters, chapter=None, quiz=None)
    return redirect(url_for('login'))



@app.route('/add_question', methods=['GET', 'POST'])
def add_question():
    if 'username' in session and session['username'] == 'admin':
        if request.method == 'POST':
            quiz_id = request.form['quiz_id']
            question_statement = request.form['question_statement']
            option1 = request.form['option1']
            option2 = request.form['option2']
            option3 = request.form['option3']
            option4 = request.form['option4']
            correct_option = request.form['correct_option']
            question = Question(quiz_id=quiz_id, question_statement=question_statement, option1=option1, option2=option2, option3=option3, option4=option4, correct_option=correct_option)
            db.session.add(question)
            db.session.commit()
            flash('Question added successfully')
            return redirect(url_for('question_management', quiz_id=quiz_id))
        quizzes = Quiz.query.all()
        return render_template('add_question.html', quizzes=quizzes)
    return redirect(url_for('login'))

@app.route('/quiz_management')
def quiz_management():
    if 'username' in session and session['username'] == 'admin':
        quizzes = Quiz.query.all()
        for quiz in quizzes:
            quiz.formatted_duration = quiz.get_duration_in_hours_minutes()  # Add formatted duration
        return render_template('quiz_management.html', quizzes=quizzes)
    return redirect(url_for('login'))

@app.route('/scores')
def scores():
    if 'username' in session:
        user_id = session['user_id']
        # Fetch scores for the logged-in user
        scores = Score.query.filter_by(user_id=user_id).all()
        return render_template('scores.html', scores=scores)
    return redirect(url_for('login'))

@app.route('/start_quiz/<int:quiz_id>', methods=['GET', 'POST'])
def start_quiz(quiz_id):
    if 'username' in session:
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            flash('Quiz not found')
            return redirect(url_for('user_dashboard'))
        questions = Question.query.filter_by(quiz_id=quiz_id).all()
        if request.method == 'POST':
            correct_answers = 0
            total_questions = len(questions)
            for question in questions:
                selected_option = request.form.get(f'question_{question.id}')
                if selected_option and int(selected_option) == question.correct_option:
                    correct_answers += 1
            score = correct_answers
            user_id = session['user_id']
            # Save the score in the database
            new_score = Score(quiz_id=quiz_id, user_id=user_id, total_scored=score)
            db.session.add(new_score)
            db.session.commit()
            return render_template('quiz_result.html', quiz=quiz, total_questions=total_questions, correct_answers=correct_answers, score=score)
        return render_template('start_quiz.html', quiz=quiz, questions=questions, total_questions=len(questions))
    return redirect(url_for('login'))

@app.route('/subject_management')
def subject_management():
    if 'username' in session and session['username'] == 'admin':
        subjects = Subject.query.all()
        return render_template('subject_management.html', subjects=subjects)
    return redirect(url_for('login'))

@app.route('/chapter_management')
def chapter_management():
    if 'username' in session and session['username'] == 'admin':
        chapters = Chapter.query.all()
        return render_template('chapter_management.html', chapters=chapters)
    return redirect(url_for('login'))

@app.route('/edit_quiz/<int:quiz_id>', methods=['GET', 'POST'])
def edit_quiz(quiz_id):
    if 'username' in session and session['username'] == 'admin':
        quiz = Quiz.query.get(quiz_id)
        if request.method == 'POST':
            quiz.chapter_id = request.form['chapter_id']
            quiz.date_of_quiz = request.form['date_of_quiz']
            quiz.time_duration = request.form['time_duration']
            db.session.commit()
            flash('Quiz updated successfully')
            return redirect(url_for('quiz_management'))
        chapters = Chapter.query.all()
        return render_template('add_quiz.html', quiz=quiz, chapters=chapters)
    return redirect(url_for('login'))

@app.route('/delete_quiz/<int:quiz_id>')
def delete_quiz(quiz_id):
    if 'username' in session and session['username'] == 'admin':
        quiz = Quiz.query.get(quiz_id)
        db.session.delete(quiz)
        db.session.commit()
        flash('Quiz deleted successfully')
        return redirect(url_for('quiz_management'))
    return redirect(url_for('login'))

@app.route('/question_management/<int:quiz_id>')
def question_management(quiz_id):
    if 'username' in session and session['username'] == 'admin':
        questions = Question.query.filter_by(quiz_id=quiz_id).all()
        return render_template('question_management.html', questions=questions, quiz_id=quiz_id)
    return redirect(url_for('login'))

@app.route('/edit_question/<int:question_id>', methods=['GET', 'POST'])
def edit_question(question_id):  # Ensure a single unique endpoint
    if 'username' in session and session['username'] == 'admin':
        question = Question.query.get(question_id)
        if not question:
            flash('Question not found')
            return redirect(url_for('quiz_management'))
        if request.method == 'POST':
            question.question_statement = request.form['question_statement']
            question.option1 = request.form['option1']
            question.option2 = request.form['option2']
            question.option3 = request.form['option3']
            question.option4 = request.form['option4']
            question.correct_option = request.form['correct_option']
            db.session.commit()
            flash('Question updated successfully')
            return redirect(url_for('quiz_details', quiz_id=question.quiz_id))
        return render_template('edit_question.html', question=question)  # Use the new template
    return redirect(url_for('login'))

@app.route('/delete_question/<int:question_id>')
def delete_question(question_id):  # Ensure a single unique endpoint
    if 'username' in session and session['username'] == 'admin':
        question = Question.query.get(question_id)
        if not question:
            flash('Question not found')
            return redirect(url_for('quiz_management'))
        quiz_id = question.quiz_id
        db.session.delete(question)
        db.session.commit()
        flash('Question deleted successfully')
        return redirect(url_for('quiz_details', quiz_id=quiz_id))
    return redirect(url_for('login'))

@app.route('/user_summary')
def user_summary():
    if 'username' in session and session['username'] != 'admin':
        user_id = session['user_id']
        # Fetch all scores for the logged-in user
        scores = Score.query.filter_by(user_id=user_id).all()

        # Calculate the number of quizzes attempted in the current month
        current_month = datetime.now().month
        current_year = datetime.now().year
        quizzes_attempted = len([score for score in scores if score.time_stamp_of_attempt.month == current_month and score.time_stamp_of_attempt.year == current_year])

        # Calculate the highest score for each quiz
        highest_scores = {}
        for score in scores:
            if score.quiz_id not in highest_scores or score.total_scored > highest_scores[score.quiz_id]:
                highest_scores[score.quiz_id] = score.total_scored

        # Calculate monthly quiz attempts
        monthly_attempts = [0] * 12
        for score in scores:
            month = score.time_stamp_of_attempt.month
            monthly_attempts[month - 1] += 1

        # Prepare data for rendering
        summary = {
            'quizzes_attempted': quizzes_attempted,
            'highest_scores': highest_scores,
            'monthly_attempts': monthly_attempts
        }

        return render_template('user_summary.html', summary=summary)
    return redirect(url_for('login'))

@app.route('/admin_summary')
def admin_summary():
    if 'username' in session and session['username'] == 'admin':
        # Fetch all quizzes
        quizzes = Quiz.query.all()
        quiz_names = [f"Quiz {quiz.id}" for quiz in quizzes]

        # Prepare data for the bar chart
        average_scores = []

        for quiz in quizzes:
            # Get all scores for the quiz
            scores = Score.query.filter_by(quiz_id=quiz.id).all()

            # Calculate the average score
            if scores:
                avg_score = sum(score.total_scored for score in scores) / len(scores)
                average_scores.append(avg_score)
            else:
                average_scores.append(0)

        # Generate bar chart using Matplotlib
        plt.figure(figsize=(10, 6))
        plt.bar(quiz_names, average_scores, color='skyblue', edgecolor='black')
        plt.xlabel('Quizzes')
        plt.ylabel('Average Score')
        plt.title('Average Quiz Scores')
        plt.xticks(rotation=45, ha='right')

        # Save the chart to a BytesIO object
        img = io.BytesIO()
        plt.savefig(img, format='png', bbox_inches='tight')
        img.seek(0)
        chart_url = base64.b64encode(img.getvalue()).decode()
        plt.close()

        # Pass data and chart to the template
        return render_template(
            'admin_summary.html',
            quiz_names=quiz_names,
            average_scores=average_scores,
            chart_url=f"data:image/png;base64,{chart_url}"
        )
    return redirect(url_for('login'))

# Rename the second admin_summary route to admin_summary_user
@app.route('/admin_summary/<int:user_id>')
def admin_summary_user(user_id):
    if 'username' in session and session['username'] == 'admin':
        # Fetch all subjects
        subjects = Subject.query.all()
        subject_names = [subject.name for subject in subjects]

        # Prepare data for charts
        top_scores = []
        user_attempts = []

        for subject in subjects:
            # Get all chapters for the subject
            chapters = Chapter.query.filter_by(subject_id=subject.id).all()
            chapter_ids = [chapter.id for chapter in chapters]

            # Get all quizzes for the chapters
            quizzes = Quiz.query.filter(Quiz.chapter_id.in_(chapter_ids)).all()
            quiz_ids = [quiz.id for quiz in quizzes]

            # Get all scores for the quizzes by the specific user
            scores = Score.query.filter(Score.quiz_id.in_(quiz_ids), Score.user_id == user_id).all()

            # Calculate top score and user attempts
            if scores:
                top_scores.append(max(score.total_scored for score in scores))
                user_attempts.append(len(scores))
            else:
                top_scores.append(0)
                user_attempts.append(0)

        return render_template(
            'admin_summary.html',
            subject_names=subject_names,
            top_scores=top_scores,
            user_attempts=user_attempts,
            user_id=user_id
        )
    return redirect(url_for('login'))

@app.route('/search', methods=['GET', 'POST'])
def search():
    if 'username' in session and session['username'] == 'admin':
        if request.method == 'POST':
            query = request.form['query']
            # Search in quizzes
            quizzes = Quiz.query.filter(Quiz.id.like(f"%{query}%")).all()
            # Search in subjects
            subjects = Subject.query.filter(Subject.name.like(f"%{query}%")).all()
            # Search in chapters
            chapters = Chapter.query.filter(Chapter.name.like(f"%{query}%")).all()
            # Search in questions
            questions = Question.query.filter(Question.question_statement.like(f"%{query}%")).all()
            return render_template(
                'search_results.html',
                query=query,
                quizzes=quizzes,
                subjects=subjects,
                chapters=chapters,
                questions=questions
            )
        return redirect(url_for('admin_dashboard'))
    return redirect(url_for('login'))

@app.route('/debug_templates')
def debug_templates():
    template_dir = os.path.join(app.root_path, app.template_folder)
    files = os.listdir(template_dir)
    return f"Template folder: {template_dir}<br>Files: {files}"

@app.route('/chapter_quizzes/<int:chapter_id>')
def chapter_quizzes(chapter_id):
    if 'username' in session and session['username'] == 'admin':
        chapter = Chapter.query.get(chapter_id)
        if not chapter:
            flash('Chapter not found')
            return redirect(url_for('chapter_management'))
        quizzes = Quiz.query.filter_by(chapter_id=chapter_id).all()
        return render_template('chapter_quizzes.html', chapter=chapter, quizzes=quizzes)
    return redirect(url_for('login'))

@app.route('/add_quiz/<int:chapter_id>', methods=['GET', 'POST'])
def add_quiz_to_chapter(chapter_id):
    if 'username' in session and session['username'] == 'admin':
        chapter = Chapter.query.get(chapter_id)
        if not chapter:
            flash('Chapter not found')
            return redirect(url_for('chapter_management'))
        if request.method == 'POST':
            try:
                date_of_quiz = datetime.strptime(request.form['date_of_quiz'], '%Y-%m-%d').date()  # Convert to `date`
            except ValueError:
                flash('Invalid date format')
                return redirect(url_for('add_quiz_to_chapter', chapter_id=chapter_id))
            time_duration = request.form['time_duration']
            remarks = request.form['remarks']
            quiz = Quiz(chapter_id=chapter_id, date_of_quiz=date_of_quiz, time_duration=time_duration, remarks=remarks)
            db.session.add(quiz)
            db.session.commit()
            flash('Quiz added successfully')
            return redirect(url_for('chapter_quizzes', chapter_id=chapter_id))
        chapters = Chapter.query.all()  # Fetch all chapters for dropdown
        return render_template('add_quiz.html', chapter=chapter, quiz=None, chapters=chapters)
    return redirect(url_for('login'))

@app.route('/edit_quiz_in_chapter/<int:quiz_id>', methods=['GET', 'POST'])
def edit_quiz_in_chapter(quiz_id):  # Renamed function to avoid conflict
    if 'username' in session and session['username'] == 'admin':
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            flash('Quiz not found')
            return redirect(url_for('chapter_management'))
        chapter = Chapter.query.get(quiz.chapter_id)  # Fetch the chapter associated with the quiz
        if request.method == 'POST':
            try:
                quiz.date_of_quiz = datetime.strptime(request.form['date_of_quiz'], '%Y-%m-%d').date()  # Convert to `date`
            except ValueError:
                flash('Invalid date format')
                return redirect(url_for('edit_quiz_in_chapter', quiz_id=quiz_id))
            quiz.time_duration = request.form['time_duration']
            quiz.remarks = request.form['remarks']
            db.session.commit()
            flash('Quiz updated successfully')
            return redirect(url_for('chapter_quizzes', chapter_id=quiz.chapter_id))
        return render_template('add_quiz.html', quiz=quiz, chapter=chapter)  # Pass chapter to the template
    return redirect(url_for('login'))

@app.route('/delete_quiz_in_chapter/<int:quiz_id>')
def delete_quiz_in_chapter(quiz_id):  # Renamed function to avoid conflict
    if 'username' in session and session['username'] == 'admin':
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            flash('Quiz not found')
            return redirect(url_for('chapter_management'))
        chapter_id = quiz.chapter_id
        db.session.delete(quiz)
        db.session.commit()
        flash('Quiz deleted successfully')
        return redirect(url_for('chapter_quizzes', chapter_id=chapter_id))
    return redirect(url_for('login'))

@app.route('/add_question/<int:quiz_id>', methods=['GET', 'POST'])
def add_question_to_quiz(quiz_id):  # Ensure unique name
    if 'username' in session and session['username'] == 'admin':
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            flash('Quiz not found')
            return redirect(url_for('quiz_management'))
        if request.method == 'POST':
            question_statement = request.form['question_statement']
            option1 = request.form['option1']
            option2 = request.form['option2']
            option3 = request.form['option3']
            option4 = request.form['option4']
            correct_option = request.form['correct_option']
            question = Question(
                quiz_id=quiz_id,
                question_statement=question_statement,
                option1=option1,
                option2=option2,
                option3=option3,
                option4=option4,
                correct_option=correct_option
            )
            db.session.add(question)
            db.session.commit()
            flash('Question added successfully')
            return redirect(url_for('quiz_details', quiz_id=quiz_id))
        return render_template('add_question.html', quiz=quiz)
    return redirect(url_for('login'))

@app.route('/quiz_details/<int:quiz_id>')
def quiz_details(quiz_id):
    if 'username' in session and session['username'] == 'admin':
        quiz = Quiz.query.get(quiz_id)
        if not quiz:
            flash('Quiz not found')
            return redirect(url_for('quiz_management'))
        questions = Question.query.filter_by(quiz_id=quiz_id).all()
        chapter = Chapter.query.get(quiz.chapter_id)
        subject = Subject.query.get(chapter.subject_id)
        return render_template('quiz_details.html', quiz=quiz, questions=questions, chapter=chapter, subject=subject)
    return redirect(url_for('login'))

@app.route('/api/quizzes')
def api_quizzes():
    if 'username' in session and session['username'] != 'admin':
        quizzes = Quiz.query.join(Chapter, Quiz.chapter_id == Chapter.id).add_columns(
            Quiz.id, Quiz.date_of_quiz, Quiz.time_duration, Chapter.name.label('chapter_name')
        ).all()
        return jsonify([
            {
                'id': quiz.id,
                'chapter_name': quiz.chapter_name,
                'date_of_quiz': quiz.date_of_quiz.strftime('%Y-%m-%d'),
                'time_duration': quiz.time_duration
            }
            for quiz in quizzes
        ])
    return jsonify([]), 403

@app.route('/view_quiz/<int:quiz_id>')
def view_quiz(quiz_id):
    # Ensure the user is logged in and is not an admin
    if 'username' not in session or session.get('username') == 'admin':
        flash('You must be logged in as a user to view quizzes.')
        return redirect(url_for('login'))

    # Fetch the quiz details
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        flash('Quiz not found.')
        return redirect(url_for('user_dashboard'))  # Redirect if the quiz does not exist

    # Fetch the chapter associated with the quiz
    chapter = Chapter.query.get(quiz.chapter_id)
    if not chapter:
        flash('Chapter not found for this quiz.')
        return redirect(url_for('user_dashboard'))  # Redirect if the chapter does not exist

    # Fetch the subject associated with the chapter
    subject = Subject.query.get(chapter.subject_id)
    if not subject:
        flash('Subject not found for this chapter.')
        return redirect(url_for('user_dashboard'))  # Redirect if the subject does not exist

    # Fetch the questions associated with the quiz
    questions = Question.query.filter_by(quiz_id=quiz_id).all()

    # Prepare quiz details for rendering
    quiz_details = {
        'id': quiz.id,
        'subject': subject.name,
        'chapter': chapter.name,
        'num_questions': len(questions),
        'date': quiz.date_of_quiz.strftime('%Y-%m-%d'),
        'duration': quiz.time_duration,
        'remarks': quiz.remarks,
        'questions': questions  # Include questions for detailed view
    }

    return render_template('view_quiz.html', quiz=quiz_details)

if __name__ == '__main__':
    app.run(debug=True)
