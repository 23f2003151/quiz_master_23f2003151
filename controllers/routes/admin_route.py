from flask import render_template, request, redirect, url_for, flash, session
from controllers.routes.auth_route import delete_chapter_from_db
from models.models import add_chapter_to_db, add_question_to_db, add_question_to_quiz, create_quiz, create_subject, delete_question_from_db, delete_user_from_db, get_all_chapters, get_all_quizzes_with_questions, get_all_subjects, get_all_subjects_with_chapters_and_questions, get_all_users, get_chapter_by_id, get_question_by_id, get_questions_by_chapter, get_questions_by_quiz, get_quiz_by_id, get_subject_wise_top_scores, get_user_attempts, get_user_by_id, get_user_quiz_performance, init_db, add_user, get_user_by_email, search_quizzes, search_subjects_and_quizzes, search_users, update_chapter_in_db, update_question_in_db

# Initialize the database
init_db()

def admin_routes(app):
    @app.route('/admin/login', methods=['GET', 'POST'])
    def admin_login():
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']

            # Hardcoded admin credentials
            if username == 'admin' and password == 'admin123':
                session['admin_logged_in'] = True
                flash('Welcome, Quiz Master!', 'success')
                return redirect(url_for('admin_dashboard'))
            else:
                flash('Invalid admin credentials!', 'danger')

        return render_template('admin_login.html')
    @app.route('/admin/dashboard')
    def admin_dashboard():
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access the dashboard.', 'danger')
            return redirect(url_for('admin_login'))

        # Fetch all subjects with their chapters and question counts
        subjects = get_all_subjects_with_chapters_and_questions()  # Assuming this function exists in models
        return render_template('admin_dashboard.html', subjects=subjects)
    @app.route('/admin/manage-users')
    def manage_users():
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        users = get_all_users()  # Fetch all users from the database
        return render_template('manage_users.html', users=users)
    ## add subject
    @app.route('/admin/add_subject', methods=['GET', 'POST'])
    def add_subject():
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        if request.method == 'POST':
            # Debugging: Print the form data
            print("Form Data:", request.form)

            # Get form data
            subject_name = request.form.get('subject_name')
            subject_description = request.form.get('subject_description')

            # Validate form data
            if not subject_name or not subject_description:
                flash('Both subject name and description are required.', 'danger')
                return redirect(url_for('add_subject'))

            # Save the subject to the database
            if create_subject(subject_name, subject_description):  # Assuming this function exists in models
                flash(f'Subject "{subject_name}" created successfully!', 'success')
            else:
                flash(f'Subject "{subject_name}" already exists!', 'danger')

            return redirect(url_for('admin_dashboard')) ## Redirect to quiz dashboard or another page

        # Render the form for GET requests
        return render_template('add_subject.html')
    ## add chapters
    @app.route('/admin/add_chapter', methods=['GET', 'POST'])
    def add_chapter():
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        if request.method == 'POST':
            # Get form data
            subject_id = request.form.get('subject_id')
            chapter_name = request.form.get('chapter_name')
            chapter_description = request.form.get('chapter_description')

            # Validate form data
            if not subject_id or not chapter_name or not chapter_description:
                flash('All fields are required.', 'danger')
                return redirect(url_for('add_chapter'))

            # Save the chapter to the database
            if add_chapter_to_db(subject_id, chapter_name, chapter_description):  # Assuming this function exists in models
                flash(f'Chapter "{chapter_name}" added successfully!', 'success')
            else:
                flash(f'Failed to add chapter "{chapter_name}".', 'danger')

            return redirect(url_for('admin_dashboard'))  # Redirect to the admin dashboard or another page

        # Fetch all subjects to display in the dropdown
        subjects = get_all_subjects()  # Assuming this function exists in models
        return render_template('add_chapter.html', subjects=subjects)
    ## add quiz question
    @app.route('/admin/add_quiz_question', methods=['GET', 'POST'])
    def add_quiz_question():
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        # Get the quiz_id from the query string
        quiz_id = request.args.get('quiz_id')
        if not quiz_id:
            flash('Quiz ID is required to add a question.', 'danger')
            return redirect(url_for('quiz_management'))

        # Fetch the quiz details
        quiz = get_quiz_by_id(quiz_id)  # Assuming this function exists in models
        if not quiz:
            flash('Quiz not found.', 'danger')
            return redirect(url_for('quiz_management'))

        if request.method == 'POST':
            # Get form data
            question_text = request.form.get('question')
            chapter_id = request.form.get('chapter')  # Extract chapter ID
            options = request.form.getlist('options[]')
            correct_option = request.form.get('correct_option')

            # Validate form data
            if not question_text or not options or not correct_option or not chapter_id:
                flash('All fields are required.', 'danger')
                return redirect(url_for('add_quiz_question', quiz_id=quiz_id))

            # Save the question to the database
            if add_question_to_quiz(quiz_id, question_text, options, correct_option, chapter_id):
                flash('Question added successfully!', 'success')
            else:
                flash('Failed to add question. Please try again.', 'danger')

            return redirect(url_for('quiz_management'))

        # Fetch all chapters to display in the dropdown
        chapters = get_all_chapters()  # Assuming this function exists in models
        return render_template('add_quiz_question.html', quiz=quiz, chapters=chapters)
    @app.route('/admin/edit_chapter/<int:chapter_id>', methods=['GET', 'POST'])
    def edit_chapter(chapter_id):
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        if request.method == 'POST':
            # Get form data
            chapter_name = request.form.get('chapter_name')
            chapter_description = request.form.get('chapter_description')

            # Validate form data
            if not chapter_name or not chapter_description:
                flash('Both chapter name and description are required.', 'danger')
                return redirect(url_for('edit_chapter', chapter_id=chapter_id))

            # Update the chapter in the database
            if update_chapter_in_db(chapter_id, chapter_name, chapter_description):  # Assuming this function exists in models
                flash(f'Chapter "{chapter_name}" updated successfully!', 'success')
            else:
                flash(f'Failed to update chapter "{chapter_name}".', 'danger')

            return redirect(url_for('admin_dashboard'))

        # Fetch the chapter details to pre-fill the form
        chapter = get_chapter_by_id(chapter_id)  # Assuming this function exists in models
        if not chapter:
            flash('Chapter not found.', 'danger')
            return redirect(url_for('admin_dashboard'))

        return render_template('edit_chapter.html', chapter=chapter)
    
    @app.route('/admin/delete_chapter/<int:chapter_id>', methods=['POST'])
    def delete_chapter(chapter_id):
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        # Delete the chapter from the database
        if delete_chapter_from_db(chapter_id):  # Assuming this function exists in models
            flash('Chapter deleted successfully!', 'success')
        else:
            flash('Failed to delete chapter. Please try again.', 'danger')

        return redirect(url_for('admin_dashboard'))
    
    @app.route('/admin/view_chapter/<int:chapter_id>', methods=['GET'])
    def view_chapter(chapter_id):
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        # Fetch chapter details from the database
        chapter = get_chapter_by_id(chapter_id)  # Assuming this function exists in models
        if not chapter:
            flash('Chapter not found.', 'danger')
            return redirect(url_for('admin_dashboard'))

        # Fetch questions for the chapter
        questions = get_questions_by_chapter(chapter_id)  # Assuming this function exists in models
        return render_template('view_chapter.html', chapter=chapter, questions=questions)
    
    ## vew all the questions 
    @app.route('/admin/view_question/<int:question_id>', methods=['GET'])
    def view_question(question_id):
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        # Fetch question details
        question = get_question_by_id(question_id)  # Assuming this function exists in models
        if not question:
            flash('Question not found.', 'danger')
            return redirect(url_for('admin_dashboard'))

        return render_template('view_question.html', question=question)
    ## edit question

    @app.route('/admin/edit_question/<int:question_id>', methods=['GET', 'POST'])
    def edit_question(question_id):
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        if request.method == 'POST':
            # Get form data
            question_text = request.form.get('question_text')
            options = request.form.getlist('options[]')
            correct_option = request.form.get('correct_option')

            # Validate and update the question
            if update_question_in_db(question_id, question_text, options, correct_option):  # Assuming this function exists in models
                flash('Question updated successfully!', 'success')
            else:
                flash('Failed to update question.', 'danger')

            return redirect(url_for('view_chapter', chapter_id=request.form.get('chapter_id')))

        # Fetch question details to pre-fill the form
        question = get_question_by_id(question_id)  # Assuming this function exists in models
        if not question:
            flash('Question not found.', 'danger')
            return redirect(url_for('admin_dashboard'))

        return render_template('edit_question.html', question=question)
    ## delete question
    @app.route('/admin/delete_question/<int:question_id>', methods=['POST'])
    def delete_question(question_id):
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        # Delete the question from the database
        if delete_question_from_db(question_id):  # Assuming this function exists in models
            flash('Question deleted successfully!', 'success')
        else:
            flash('Failed to delete question.', 'danger')

        return redirect(url_for('admin_dashboard'))
    
    @app.route('/admin/quiz_management', methods=['GET'])
    def quiz_management():
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        # Fetch all quizzes with their questions
        quizzes = get_all_quizzes_with_questions()  # Assuming this function exists in models
        # print("Quizzes:", quizzes)  # Debugging: Print the quizzes
        return render_template('quiz_management.html', quizzes=quizzes)
    @app.route('/admin/add_quiz', methods=['GET', 'POST'])
    def add_quiz():
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        if request.method == 'POST':
            # Get form data
            quiz_name = request.form.get('quiz_name')
            chapter_id = request.form.get('chapter_id')
            quiz_date = request.form.get('quiz_date')
            quiz_duration = request.form.get('quiz_duration')

            # Validate form data
            if not quiz_name or not chapter_id or not quiz_date or not quiz_duration:
                flash('All fields are required.', 'danger')
                return redirect(url_for('add_quiz'))

            # Save the quiz to the database
            if create_quiz(quiz_name, chapter_id, quiz_date, quiz_duration):  # Assuming this function exists in models
                flash(f'Quiz "{quiz_name}" created successfully!', 'success')
            else:
                flash('Failed to create quiz. Please try again.', 'danger')

            return redirect(url_for('quiz_management'))

        # Fetch all chapters to display in the dropdown
        chapters = get_all_chapters()  # Assuming this function exists in models
        # print("Chapters:", chapters)    
        for chapter in chapters:
            print(f"Chapter ID: {chapter[0]}, Chapter Name: {chapter[1]}")
        return render_template('add_quiz.html', chapters=chapters)
    @app.route('/admin/view_quiz/<int:quiz_id>', methods=['GET'])
    def view_quiz(quiz_id):
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        # Fetch quiz details
        quiz = get_quiz_by_id(quiz_id)  # Assuming this function exists in models
        if not quiz:
            flash('Quiz not found.', 'danger')
            return redirect(url_for('quiz_management'))

        # Fetch all questions for the quiz
        questions = get_questions_by_quiz(quiz_id)

        return render_template('view_quiz.html', quiz=quiz, questions=questions)
    
    @app.route('/admin/quiz_summary', methods=['GET'])
    def admin_quiz_summary():
        # Fetch subject-wise top scores and user attempts
        subject_top_scores = get_subject_wise_top_scores()  # Subject-wise top scores
        user_attempts = get_user_attempts()  # User attempts data

        # Render the admin summary page
        return render_template('admin_quiz_summary.html', subject_top_scores=subject_top_scores, user_attempts=user_attempts)
    @app.route('/admin/delete_user/<int:user_id>', methods=['POST'])
    def delete_user(user_id):
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        # Delete the user from the database
        if delete_user_from_db(user_id):  # Assuming this function exists in models
            flash('User deleted successfully!', 'success')
        else:
            flash('Failed to delete user. Please try again.', 'danger')

        return redirect(url_for('manage_users'))


    @app.route('/admin/view_user/<int:user_id>', methods=['GET'])
    def view_user(user_id):
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        # Fetch user details and quiz performance
        user = get_user_by_id(user_id)  # Assuming this function exists in models
        quiz_performance = get_user_quiz_performance(user_id)  # Assuming this function exists in models

        if not user:
            flash('User not found.', 'danger')
            return redirect(url_for('manage_users'))

        # Render the user details page
        return render_template('view_user.html', user=user, quiz_performance=quiz_performance)
    


    ## search
    @app.route('/admin/search', methods=['GET'])
    def search():
        if not session.get('admin_logged_in'):
            flash('Please log in as admin to access this page.', 'danger')
            return redirect(url_for('admin_login'))

        query = request.args.get('query', '').strip()
        context = request.args.get('context', '')

        if not query:
            flash('Please enter a search term.', 'warning')
            return redirect(url_for(context))

        # Search logic based on context
        if context == 'admin_dashboard':
            # Search for subjects or quizzes
            results = search_subjects_and_quizzes(query)
            return render_template('search_results.html', results=results, query=query, context='dashboard')
        elif context == 'quiz_management':
            # Search for quizzes
            results = search_quizzes(query)
            return render_template('search_results.html', results=results, query=query, context='quiz_management')
        elif context == 'manage_users':
            # Search for users
            results = search_users(query)
            return render_template('search_results.html', results=results, query=query, context='manage_users')
        else:
            flash('Invalid search context.', 'danger')
            return redirect(url_for('admin_dashboard'))