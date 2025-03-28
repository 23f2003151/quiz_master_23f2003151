import datetime
from flask import render_template, request, redirect, url_for, flash, session
from models.models import get_all_quizzes, get_month_wise_quiz_data, get_questions_by_quiz, get_quiz_by_id, get_quiz_details, get_subject_wise_quiz_data, get_user_quiz_scores, init_db, save_quiz_results

# Initialize the database
init_db()
def user_routes(app):
    @app.route('/user/dashboard', methods=['GET'])
    def user_dashboard():
        if not session.get('user_id'):
            flash('Please log in to access the dashboard.', 'danger')
            return redirect(url_for('login'))

        # Fetch upcoming quizzes
        quizzes = get_all_quizzes()  # Assuming this function exists in models

        # Add the number of questions for each quiz
        updated_quizzes = []
        for quiz in quizzes:
            question_count = len(get_questions_by_quiz(quiz['id']))  # Assuming quiz has an 'id' field
            quiz['question_count'] = question_count
            updated_quizzes.append(quiz)
        print(updated_quizzes)  # Debugging line to check the quizzes
        user_name = session.get('user_name', 'User')  # Fetch the user's name from the session
        return render_template('user_dashboard.html', quizzes=updated_quizzes, user_name=user_name)
    
    @app.route('/user/view_quiz_details/<int:quiz_id>', methods=['GET'])
    def view_quiz_details(quiz_id):
        if not session.get('user_id'):
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))

        # Fetch quiz details
        quiz = get_quiz_details(quiz_id)  # Assuming this function exists in models
        if not quiz:
            flash('Quiz not found.', 'danger')
            return redirect(url_for('user_dashboard'))

        # Render the quiz details page
        return render_template('view_quiz.html', quiz=quiz)
    @app.route('/user/attend_quiz/<int:quiz_id>', methods=['GET', 'POST'])
    def attend_quiz(quiz_id):
        if not session.get('user_id'):
            flash('Please log in to access the quiz.', 'danger')
            return redirect(url_for('login'))

        # Fetch quiz details
        quiz = get_quiz_by_id(quiz_id)  # Assuming this function exists in models
        if not quiz:
            flash('Quiz not found.', 'danger')
            return redirect(url_for('user_dashboard'))

        # Fetch all questions for the quiz
        questions = get_questions_by_quiz(quiz_id)  # Assuming this function exists in models
        total_questions = len(questions)

        # Handle case where there are no questions
        if not questions:
            flash('This quiz has no questions.', 'warning')
            return redirect(url_for('user_dashboard'))

        # Get the current question index from the query string (default to 0)
        question_index = int(request.args.get('question_index', 0))

        # Validate question_index
        if question_index < 0 or question_index >= total_questions:
            flash('Invalid question index.', 'danger')
            return redirect(url_for('user_dashboard'))

        current_question = questions[question_index]

        # Handle form submission
        if request.method == 'POST':
            # Save the user's answer
            user_answers = session.get('user_answers', {})

            # Convert keys to strings for JSON serialization
            user_answers = {str(k): v for k, v in user_answers.items()}

            # Save the current answer
            user_answers[str(question_index)] = int(request.form.get('answer', -1))

            # Store the updated answers back in the session
            session['user_answers'] = user_answers

            # Redirect to the next question or submit the quiz if it's the last question
            if question_index + 1 < total_questions:
                return redirect(url_for('attend_quiz', quiz_id=quiz_id, question_index=question_index + 1))
            else:
                return redirect(url_for('submit_quiz', quiz_id=quiz_id))

        # Convert keys back to integers for processing
        user_answers = session.get('user_answers', {})
        user_answers = {int(k): v for k, v in user_answers.items()}

        # Render the quiz page
        return render_template('attend_quiz.html', quiz=quiz, current_question=current_question,
                            current_question_index=question_index, total_questions=total_questions,
                            user_answers=user_answers)
    @app.route('/user/submit_quiz/<int:quiz_id>', methods=['POST', 'GET'])
    def submit_quiz(quiz_id):
        if not session.get('user_id'):
            flash('Please log in to access the quiz.', 'danger')
            return redirect(url_for('login'))

        # Fetch quiz details and questions
        quiz = get_quiz_by_id(quiz_id)  # Assuming this function exists in models
        questions = get_questions_by_quiz(quiz_id)  # Assuming this function exists in models

        # Calculate the score
        user_answers = session.get('user_answers', {})
        correct_answers = 0
        incorrect_answers = 0
        unattempted_questions = 0

        for i, question in enumerate(questions):
            user_answer = user_answers.get(str(i))
            if user_answer is None or user_answer == -1:
                unattempted_questions += 1
            elif user_answer == question['correct_option']:
                correct_answers += 1
            else:
                incorrect_answers += 1

        # Calculate time taken (if timer was implemented)
        start_time = session.get('quiz_start_time')
        end_time = datetime.datetime.now()
        time_taken = (end_time - start_time).total_seconds() // 60 if start_time else 0

        # Store the results in the database
        user_id = session.get('user_id')
        save_quiz_results(user_id, quiz_id, correct_answers, incorrect_answers, unattempted_questions, time_taken)

        # Clear user answers from the session
        session.pop('user_answers', None)
        session.pop('quiz_start_time', None)

        # Render the results page
        return render_template('submit_quiz.html', quiz=quiz, correct_answers=correct_answers,
                            incorrect_answers=incorrect_answers, unattempted_questions=unattempted_questions,
                            total_questions=len(questions), time_taken=time_taken)
    
    @app.route('/user/quiz_scores', methods=['GET'])
    def quiz_scores():
        if not session.get('user_id'):
            flash('Please log in to access your scores.', 'danger')
            return redirect(url_for('login'))

        # Fetch the user's quiz scores
        user_id = session.get('user_id')
        scores = get_user_quiz_scores(user_id)  # Assuming this function exists in models

        # Render the quiz scores page
        return render_template('quiz_scores.html', scores=scores)
    @app.route('/user/quiz_summary', methods=['GET'])
    def quiz_summary():
        if not session.get('user_id'):
            flash('Please log in to access your summary.', 'danger')
            return redirect(url_for('login'))

        # Fetch the user's quiz summary data
        user_id = session.get('user_id')
        subject_data = get_subject_wise_quiz_data(user_id)  # Subject-wise data
        month_data = get_month_wise_quiz_data(user_id)  # Month-wise data

        # Render the summary page
        return render_template('quiz_summary.html', subject_data=subject_data, month_data=month_data)