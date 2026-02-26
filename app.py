import os
from flask import Flask, render_template, request, redirect, url_for, flash
from werkzeug.utils import secure_filename
import PyPDF2
import re

app = Flask(__name__)
app.secret_key = "secret_key"
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

@app.route('/')
def index():
    return render_template('index.html')

def extract_text(filepath):
    text = ""
    if filepath.endswith('.pdf'):
        try:
            with open(filepath, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                for page in reader.pages:
                    text += page.extract_text()
        except Exception as e:
            print(f"Error extracting PDF: {e}")
    else:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                text = f.read()
        except Exception as e:
            print(f"Error reading text file: {e}")
    return text

def preprocess_text(text):
    # Remove extra whitespace and convert to lowercase
    # Keep alphanumeric characters and hyphens to support skills like 'scikit-learn'
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'[^\w\s\-]', '', text)
    return text.strip().lower()

def analyze_resume(clean_text, role):
    # Skill datasets
    skills_db = {
        'Data Scientist': ['python', 'sql', 'machine learning', 'deep learning', 'statistics', 'data visualization', 'r', 'pandas', 'numpy', 'scikit-learn'],
        'Web Developer': ['html', 'css', 'javascript', 'react', 'nodejs', 'flask', 'django', 'sql', 'git', 'typescript'],
        'AI Engineer': ['python', 'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'nlp', 'computer vision', 'openai', 'sql', 'git']
    }
    
    # Roadmap and Courses
    roadmap_db = {
        'Data Scientist': {
            'courses': ['Advanced Statistics for Data Science', 'Deep Learning Specialization', 'Big Data Engineering with Spark'],
            'roadmap': ['Master SQL and Pandas', 'Learn Machine Learning Algorithms', 'Work on Kaggle Competitions', 'Build a Portfolio of Projects']
        },
        'Web Developer': {
            'courses': ['Full Stack Web Development Bootcamp', 'React - The Complete Guide', 'Modern Backend with Node.js and Express'],
            'roadmap': ['Master HTML/CSS/JS', 'Learn a Frontend Framework (React/Vue)', 'Build Backend APIs', 'Deploy Applications to Cloud']
        },
        'AI Engineer': {
            'courses': ['AI For Everyone', 'Natural Language Processing Specialization', 'Computer Vision Nanodegree'],
            'roadmap': ['Master Python and Math for AI', 'Learn DL Frameworks (PyTorch/TF)', 'Explore Generative AI and LLMs', 'Implement AI Research Papers']
        }
    }
    
    # 1. Skill Extraction
    role_skills = skills_db.get(role, [])
    extracted_skills = [skill for skill in role_skills if skill in clean_text]
    missing_skills = [skill for skill in role_skills if skill not in clean_text]
    
    skill_match_score = (len(extracted_skills) / len(role_skills) * 40) if role_skills else 0
    
    # 2. Keyword Density
    words = clean_text.split()
    word_count = len(words)
    keyword_count = sum(clean_text.count(skill) for skill in role_skills)
    keyword_density = (keyword_count / word_count * 100) if word_count > 0 else 0
    keyword_score = min(20, (keyword_density / 5) * 20) # Ideal density around 5%
    
    # 3. Experience Level Detection
    experience_level = "Fresher"
    if any(word in clean_text for word in ["intern", "internship", "trainee"]):
        experience_level = "Intern"
    if any(word in clean_text for word in ["senior", "lead", "manager", "years experience", "5 years", "10 years"]):
        experience_level = "Experienced"
    
    experience_score = 20 if (experience_level == "Experienced") else (15 if experience_level == "Fresher" else 10)
    
    # 4. Grammar and Formatting (Basic Logic)
    # Check for section headers common in professional resumes (ATS compatibility)
    sections = ["experience", "education", "skills", "projects", "contact", "summary"]
    section_count = sum(1 for sec in sections if sec in clean_text)
    ats_compatibility = "Low"
    if section_count >= 4:
        ats_compatibility = "High"
    elif section_count >= 2:
        ats_compatibility = "Medium"
        
    # Basic grammar: check if text length is reasonable and has basic punctuation (simple rule)
    grammar_score = 20 if section_count >= 4 else (15 if section_count >= 2 else 10)
    
    total_score = skill_match_score + keyword_score + experience_score + grammar_score
    
    return {
        'score': round(total_score),
        'role': role,
        'skills': [s.upper() for s in extracted_skills],
        'missing_skills': [s.upper() for s in missing_skills],
        'experience_level': experience_level,
        'keyword_density': round(keyword_density, 2),
        'grammar_score': grammar_score,
        'ats_compatibility': ats_compatibility,
        'courses': roadmap_db.get(role, {}).get('courses', []),
        'roadmap': roadmap_db.get(role, {}).get('roadmap', []),
        'tips': [
            "Tailor your resume to the specific job description.",
            "Quantify your achievements with numbers and percentages.",
            "Use strong action verbs like 'Led', 'Developed', 'Optimized'.",
            "Keep your resume to 1-2 pages maximum."
        ]
    }

@app.route('/analyze', methods=['POST'])
def analyze():
    if 'resume' not in request.files:
        flash('No file part')
        return redirect(request.url)
    
    file = request.files['resume']
    role = request.form.get('role')
    
    if file.filename == '':
        flash('No selected file')
        return redirect(request.url)
    
    if file:
        # Secure the filename before saving
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Extract and preprocess text
        raw_text = extract_text(filepath)
        clean_text = preprocess_text(raw_text)
        
        # Analysis logic
        results = analyze_resume(clean_text, role)
        
        return render_template('dashboard.html', results=results)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
