import sqlite3

DB_PATH = 'database/quiz_master.db'

def init_db(db_path=DB_PATH):
    """Initialize the SQLite database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            qualification TEXT NOT NULL,
            dob TEXT NOT NULL
        )
    ''')

    # Create subjects table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT NOT NULL
        )
    ''')

    # Create chapters table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chapters (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT NOT NULL,
            subject_id INTEGER NOT NULL,
            FOREIGN KEY (subject_id) REFERENCES subjects (id)
        )
    ''')

    # Create quiz questions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_questions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            options TEXT NOT NULL,
            correct_option TEXT NOT NULL,
            chapter_id INTEGER NOT NULL,
            quiz_id INTEGER,  -- Added quiz_id column
            FOREIGN KEY (chapter_id) REFERENCES chapters (id),
            FOREIGN KEY (quiz_id) REFERENCES quizzes (id) ON DELETE CASCADE
        )
    ''')
    # Create quizzes table
        # Create quizzes table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quizzes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            chapter_id INTEGER NOT NULL,
            date DATE NOT NULL,
            duration INTEGER NOT NULL,
            FOREIGN KEY (chapter_id) REFERENCES chapters (id) ON DELETE CASCADE
        )
    ''')
    # Create user_quiz_results table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS quiz_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            quiz_id INTEGER NOT NULL,
            correct_answers INTEGER NOT NULL,
            incorrect_answers INTEGER NOT NULL,
            unattempted_questions INTEGER NOT NULL,
            time_taken INTEGER NOT NULL,
            submission_time DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id),
            FOREIGN KEY (quiz_id) REFERENCES quizzes(id)
        )
    ''')

    conn.commit()
    conn.close()

def add_user(email, password, full_name, qualification, dob, db_path=DB_PATH):
    """Add a new user to the database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO users (email, password, full_name, qualification, dob)
            VALUES (?, ?, ?, ?, ?)
        ''', (email, password, full_name, qualification, dob))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False
    
def get_user_by_email(email, db_path=DB_PATH):
    """Retrieve a user by email."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
    user = cursor.fetchone()
    conn.close()
    return user
# User Management
def get_all_chapters(db_path=DB_PATH):
    """Retrieve all chapters."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT chapters.id, chapters.name, subjects.name FROM chapters JOIN subjects ON chapters.subject_id = subjects.id')
    chapters = cursor.fetchall()
    conn.close()
    return chapters

def get_quiz_questions_by_chapter(chapter_id, db_path=DB_PATH):
    """Retrieve all quiz questions for a specific chapter."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT id, question, options, correct_option FROM quiz_questions WHERE chapter_id = ?', (chapter_id,))
    questions = cursor.fetchall()
    conn.close()
    return questions

## add subject
def create_subject(name, description, db_path=DB_PATH):
    """Create a new subject with a name and description."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('INSERT INTO subjects (name, description) VALUES (?, ?)', (name, description))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False
    
## get all subjects 
def get_all_subjects(db_path=DB_PATH):
    """Retrieve all subjects from the database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, description FROM subjects')
    subjects = cursor.fetchall()
    conn.close()
    return subjects

## add chapters to db
def add_chapter_to_db(subject_id, chapter_name, chapter_description, db_path=DB_PATH):
    """Add a new chapter to the database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO chapters (name, description, subject_id)
            VALUES (?, ?, ?)
        ''', (chapter_name, chapter_description, subject_id))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False
    
def add_question_to_db(chapter_id, question, options, correct_option, db_path=DB_PATH):
    """Add a new quiz question to the database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO quiz_questions (chapter_id, question, options, correct_option)
            VALUES (?, ?, ?, ?)
        ''', (chapter_id, question, ','.join(options), correct_option))
        conn.commit()
        conn.close()
        return True
    except sqlite3.IntegrityError:
        return False
## get all subjects with chapters and questions
def get_all_subjects_with_chapters_and_questions(db_path=DB_PATH):
    """Fetch all subjects with their chapters and question counts."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Fetch all subjects
    cursor.execute('SELECT id, name FROM subjects')
    subjects = cursor.fetchall()

    result = []
    for subject in subjects:
        subject_id, subject_name = subject

        # Fetch chapters for the subject
        cursor.execute('SELECT id, name FROM chapters WHERE subject_id = ?', (subject_id,))
        chapters = cursor.fetchall()

        # Fetch question count for each chapter
        chapter_data = []
        for chapter in chapters:
            chapter_id, chapter_name = chapter
            cursor.execute('SELECT COUNT(*) FROM quiz_questions WHERE chapter_id = ?', (chapter_id,))
            question_count = cursor.fetchone()[0]
            chapter_data.append({
                'id': chapter_id,
                'name': chapter_name,
                'question_count': question_count
            })

        result.append({
            'id': subject_id,
            'name': subject_name,
            'chapters': chapter_data
        })

    conn.close()
    return result

def update_chapter_in_db(chapter_id, name, description, db_path=DB_PATH):
    """Update a chapter's details in the database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE chapters
            SET name = ?, description = ?
            WHERE id = ?
        ''', (name, description, chapter_id))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error:
        return False
    
def get_chapter_by_id(chapter_id, db_path=DB_PATH):
    """Fetch a chapter by its ID."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, description FROM chapters WHERE id = ?', (chapter_id,))
    chapter = cursor.fetchone()
    conn.close()
    if chapter:
        return {
            'id': chapter[0],
            'name': chapter[1],
            'description': chapter[2]
        }
    return None
def get_questions_by_chapter(chapter_id, db_path=DB_PATH):
    """Fetch all questions for a specific chapter."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT id, question FROM quiz_questions WHERE chapter_id = ?', (chapter_id,))
    questions = cursor.fetchall()
    conn.close()
    return [{'id': q[0], 'text': q[1]} for q in questions]

def get_question_by_id(question_id, db_path=DB_PATH):
    """Fetch a question by its ID."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT id, chapter_id, question, options, correct_option FROM quiz_questions WHERE id = ?', (question_id,))
    question = cursor.fetchone()
    conn.close()
    if question:
        return {
            'id': question[0],
            'chapter_id': question[1],  # Include chapter_id
            'text': question[2],
            'options': question[3].split(','),  # Assuming options are stored as a comma-separated string
            'correct_option': question[4]
        }
    return None
def update_question_in_db(question_id, question_text, options, correct_option, db_path=DB_PATH):
    """
    Update a question in the database.

    :param question_id: ID of the question to update
    :param question_text: Updated question text
    :param options: List of updated options
    :param correct_option: Updated correct option (1-4)
    :param db_path: Path to the database
    :return: True if the update was successful, False otherwise
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Update the question in the database
        cursor.execute('''
            UPDATE quiz_questions
            SET question = ?, options = ?, correct_option = ?
            WHERE id = ?
        ''', (question_text, ','.join(options), correct_option, question_id))

        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error updating question: {e}")
        return False
def delete_question_from_db(question_id, db_path=DB_PATH):
    """Delete a question from the database by its ID."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM quiz_questions WHERE id = ?', (question_id,))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error:
        return False
    
def get_all_quizzes_with_questions(db_path=DB_PATH):
    """Fetch all quizzes with their details and associated questions."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Fetch all quizzes with their associated chapter details
    cursor.execute('''
        SELECT quizzes.id, quizzes.name, quizzes.date, quizzes.duration, chapters.name AS chapter_name
        FROM quizzes
        JOIN chapters ON quizzes.chapter_id = chapters.id
    ''')
    quizzes = cursor.fetchall()

    result = []
    for quiz in quizzes:
        quiz_id, quiz_name, quiz_date, quiz_duration, chapter_name = quiz

        # Fetch questions for the quiz
        cursor.execute('SELECT id, question FROM quiz_questions WHERE quiz_id = ?', (quiz_id,))
        questions = cursor.fetchall()

        question_data = [{'id': q[0], 'text': q[1]} for q in questions]
        result.append({
            'id': quiz_id,
            'name': quiz_name,
            'date': quiz_date,
            'duration': quiz_duration,
            'chapter_name': chapter_name,
            'questions': question_data
        })

    conn.close()
    return result
def create_quiz(name, chapter_id, date, duration, db_path=DB_PATH):
    """Create a new quiz in the database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO quizzes (name, chapter_id, date, duration)
            VALUES (?, ?, ?, ?)
        ''', (name, chapter_id, date, duration))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error creating quiz: {e}")
        return False
def get_quiz_by_id(quiz_id, db_path=DB_PATH):
    """Fetch a quiz by its ID."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT id, name FROM quizzes WHERE id = ?', (quiz_id,))
    quiz = cursor.fetchone()
    conn.close()
    if quiz:
        return {'id': quiz[0], 'name': quiz[1]}
    return None
def add_question_to_quiz(quiz_id, question_text, options, correct_option, chapter_id, db_path=DB_PATH):
    """Add a question to a specific quiz."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO quiz_questions (quiz_id, question, options, correct_option, chapter_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (quiz_id, question_text, ','.join(options), correct_option, chapter_id))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error adding question to quiz: {e}")
        return False
def get_questions_by_quiz(quiz_id, db_path=DB_PATH):
    """Fetch all questions for a specific quiz."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Fetch all questions for the given quiz ID
    cursor.execute('''
        SELECT id, question, options, correct_option
        FROM quiz_questions
        WHERE quiz_id = ?
    ''', (quiz_id,))
    questions = cursor.fetchall()

    # Format the result as a list of dictionaries
    result = []
    for question in questions:
        question_id, question_text, options, correct_option = question
        result.append({
            'id': question_id,
            'text': question_text,
            'options': options.split(','),  # Split options into a list
            'correct_option': correct_option
        })

    conn.close()
    return result


###
def get_all_quizzes(db_path=DB_PATH):
    """Fetch all quizzes."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Fetch all quizzes
    cursor.execute('''
        SELECT id, name, date, duration
        FROM quizzes
        ORDER BY date ASC
    ''')
    quizzes = cursor.fetchall()

    # Format the result as a list of dictionaries
    result = [{'id': q[0], 'name': q[1], 'date': q[2], 'duration': q[3]} for q in quizzes]

    conn.close()
    return result
def get_quiz_by_id(quiz_id, db_path=DB_PATH):
    """Fetch a quiz by its ID."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT id, name, duration FROM quizzes WHERE id = ?', (quiz_id,))
    quiz = cursor.fetchone()
    conn.close()
    if quiz:
        return {'id': quiz[0], 'name': quiz[1], 'duration': quiz[2]}
    return None
def get_questions_by_quiz(quiz_id, db_path=DB_PATH):
    """Fetch all questions for a specific quiz."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute('SELECT id, question, options, correct_option FROM quiz_questions WHERE quiz_id = ?', (quiz_id,))
    questions = cursor.fetchall()
    conn.close()
    
    if not questions:
        print(f"No questions found for quiz_id: {quiz_id}")
    return [{'id': q[0], 'text': q[1], 'options': q[2].split(','), 'correct_option': q[3]} for q in questions]


def get_quiz_details(quiz_id, db_path=DB_PATH):
    """Fetch detailed information about a specific quiz."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Fetch quiz details along with subject and chapter
    cursor.execute('''
        SELECT quizzes.name, subjects.name AS subject, chapters.name AS chapter, 
               COUNT(quiz_questions.id) AS num_questions, quizzes.date, quizzes.duration
        FROM quizzes
        JOIN chapters ON quizzes.chapter_id = chapters.id
        JOIN subjects ON chapters.subject_id = subjects.id
        LEFT JOIN quiz_questions ON quizzes.id = quiz_questions.quiz_id
        WHERE quizzes.id = ?
        GROUP BY quizzes.id
    ''', (quiz_id,))
    quiz = cursor.fetchone()

    conn.close()

    if quiz:
        return {
            'name': quiz[0],
            'subject': quiz[1],
            'chapter': quiz[2],
            'num_questions': quiz[3],
            'date': quiz[4],
            'duration': quiz[5]
        }
    return None

def save_quiz_results(user_id, quiz_id, correct_answers, incorrect_answers, unattempted_questions, time_taken, db_path=DB_PATH):
    """Save the quiz results to the database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO quiz_results (user_id, quiz_id, correct_answers, incorrect_answers, unattempted_questions, time_taken)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (user_id, quiz_id, correct_answers, incorrect_answers, unattempted_questions, time_taken))
        conn.commit()
        conn.close()
    except sqlite3.Error as e:
        print(f"Error saving quiz results: {e}")
    
def get_user_quiz_scores(user_id, db_path=DB_PATH):
    """Fetch all quiz scores for a specific user."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Fetch quiz scores
    cursor.execute('''
        SELECT quizzes.name AS quiz_name, quiz_results.correct_answers, 
               quiz_results.incorrect_answers, quiz_results.unattempted_questions, 
               quiz_results.time_taken, quiz_results.submission_time, 
               COUNT(quiz_questions.id) AS total_questions
        FROM quiz_results
        JOIN quizzes ON quiz_results.quiz_id = quizzes.id
        LEFT JOIN quiz_questions ON quizzes.id = quiz_questions.quiz_id
        WHERE quiz_results.user_id = ?
        GROUP BY quiz_results.id
        ORDER BY quiz_results.submission_time DESC
    ''', (user_id,))
    scores = cursor.fetchall()

    # Format the result as a list of dictionaries
    result = []
    for score in scores:
        result.append({
            'quiz_name': score[0],
            'correct_answers': score[1],
            'incorrect_answers': score[2],
            'unattempted_questions': score[3],
            'time_taken': score[4],
            'submission_time': score[5],
            'total_questions': score[6],
            'score_percentage': (score[1] / score[6]) * 100 if score[6] > 0 else 0
        })

    conn.close()
    return result

def get_subject_wise_quiz_data(user_id, db_path=DB_PATH):
    """Fetch subject-wise quiz attendance data."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Fetch subject-wise quiz attendance
    cursor.execute('''
        SELECT subjects.name AS subject, COUNT(quiz_results.id) AS quiz_count
        FROM quiz_results
        JOIN quizzes ON quiz_results.quiz_id = quizzes.id
        JOIN chapters ON quizzes.chapter_id = chapters.id
        JOIN subjects ON chapters.subject_id = subjects.id
        WHERE quiz_results.user_id = ?
        GROUP BY subjects.id
    ''', (user_id,))
    data = cursor.fetchall()

    conn.close()
    return [{'subject': row[0], 'quiz_count': row[1]} for row in data]
def get_month_wise_quiz_data(user_id, db_path=DB_PATH):
    """Fetch month-wise quiz attendance data."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Fetch month-wise quiz attendance
    cursor.execute('''
        SELECT strftime('%Y-%m', quiz_results.submission_time) AS month, COUNT(quiz_results.id) AS quiz_count
        FROM quiz_results
        WHERE quiz_results.user_id = ?
        GROUP BY month
        ORDER BY month ASC
    ''', (user_id,))
    data = cursor.fetchall()

    conn.close()
    return [{'month': row[0], 'quiz_count': row[1]} for row in data]
def get_subject_wise_top_scores(db_path=DB_PATH):
    """Fetch subject-wise top scores."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Fetch subject-wise top scores
    cursor.execute('''
        SELECT subjects.name AS subject, MAX(quiz_results.correct_answers) AS top_score
        FROM quiz_results
        JOIN quizzes ON quiz_results.quiz_id = quizzes.id
        JOIN chapters ON quizzes.chapter_id = chapters.id
        JOIN subjects ON chapters.subject_id = subjects.id
        GROUP BY subjects.id
    ''')
    data = cursor.fetchall()

    conn.close()
    return [{'subject': row[0], 'top_score': row[1]} for row in data]
def get_user_attempts(db_path=DB_PATH):
    """Fetch user attempts data."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # Fetch user attempts
    cursor.execute('''
        SELECT users.id, COUNT(quiz_results.id) AS attempts
        FROM quiz_results
        JOIN users ON quiz_results.user_id = users.id
        GROUP BY users.id
        ORDER BY attempts DESC
    ''')
    data = cursor.fetchall()

    conn.close()
    return [{'id': row[0], 'attempts': row[1]} for row in data]

def get_all_users(db_path=DB_PATH):
    """Fetch all users from the database."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT id, email, 
               (SELECT COUNT(*) FROM quiz_results WHERE quiz_results.user_id = users.id) AS quizzes_attended
        FROM users
    ''')
    users = cursor.fetchall()

    conn.close()
    return [{'id': row[0], 'email': row[1], 'quizzes_attended': row[2]} for row in users]  # Corrected index from row[3] to row[2]

def delete_user_from_db(user_id, db_path=DB_PATH):
    """Delete a user from the database."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Delete the user
        cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error deleting user: {e}")
        return False

def get_user_by_id(user_id, db_path=DB_PATH):
    """Fetch user details by ID."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('SELECT id, email FROM users WHERE id = ?', (user_id,))
    user = cursor.fetchone()

    conn.close()
    if user:
        return {'id': user[0], 'email': user[1]}
    return None

def get_user_quiz_performance(user_id, db_path=DB_PATH):
    """Fetch quiz performance for a specific user."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT quizzes.name AS quiz_name, quiz_results.correct_answers, 
               quiz_results.incorrect_answers, quiz_results.unattempted_questions, 
               quiz_results.time_taken, quiz_results.submission_time
        FROM quiz_results
        JOIN quizzes ON quiz_results.quiz_id = quizzes.id
        WHERE quiz_results.user_id = ?
        ORDER BY quiz_results.submission_time DESC
    ''', (user_id,))
    performance = cursor.fetchall()

    conn.close()
    return [{'quiz_name': row[0], 'correct_answers': row[1], 'incorrect_answers': row[2],
             'unattempted_questions': row[3], 'time_taken': row[4], 'submission_time': row[5]} for row in performance]


def search_subjects_and_quizzes(query, db_path=DB_PATH):
    """Search for subjects or quizzes."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        SELECT 'Subject' AS type, subjects.name AS name
        FROM subjects
        WHERE subjects.name LIKE ?
        UNION
        SELECT 'Quiz' AS type, quizzes.name AS name
        FROM quizzes
        WHERE quizzes.name LIKE ?
    ''', (f'%{query}%', f'%{query}%'))
    results = cursor.fetchall()

    conn.close()
    return [{'type': row[0], 'name': row[1]} for row in results]
def search_quizzes(query, db_path=DB_PATH):
    """Search for quizzes."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('SELECT name FROM quizzes WHERE name LIKE ?', (f'%{query}%',))
    results = cursor.fetchall()

    conn.close()
    return [{'name': row[0]} for row in results]
def search_users(query, db_path=DB_PATH):
    """Search for users."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('SELECT full_name, email FROM users WHERE full_name LIKE ? OR email LIKE ?', (f'%{query}%', f'%{query}%'))
    results = cursor.fetchall()

    conn.close()
    return [{'name': row[0], 'email': row[1]} for row in results]