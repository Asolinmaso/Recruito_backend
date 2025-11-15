#!/usr/bin/env python3
"""
Add sample documents to the vector store
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from vector_store import VectorStore
import os

SAMPLE_DOCUMENTS = [
    {
        "text": """
        Software Engineer at TechNova Solutions

        TechNova Solutions is seeking a passionate Software Engineer to join our innovative team.
        The ideal candidate should have:
        - 3+ years of experience in Python and Django
        - Proficiency in React.js and Node.js
        - Experience with AWS cloud services
        - Strong knowledge of RESTful APIs and microservices
        - Bachelor's degree in Computer Science or equivalent

        Location: Bangalore, India | Salary: ₹12-18 LPA | Type: Full-time
        Benefits: Health insurance, flexible working, learning allowance, stock options.
        """,
        "metadata": {"source": "job_postings", "company": "TechNova Solutions", "department": "Engineering", "type": "full-time", "skills": ["Python", "Django", "React.js", "Node.js", "AWS"], "location": "Bangalore"}
    },
    {
        "text": """
        Full Stack Developer at InnovateLabs

        InnovateLabs is looking for a Full Stack Developer to build cutting-edge web applications.
        Requirements:
        - 2+ years of experience with MERN stack (MongoDB, Express.js, React, Node.js)
        - Proficiency in TypeScript and GraphQL
        - Experience with Docker and Kubernetes
        - Knowledge of CI/CD pipelines
        - Strong problem-solving and communication skills

        Location: Mumbai, India | Salary: ₹10-15 LPA | Type: Full-time
        Perks: Remote work options, health benefits, performance bonuses.
        """,
        "metadata": {"source": "job_postings", "company": "InnovateLabs", "department": "Engineering", "type": "full-time", "skills": ["MongoDB", "Express.js", "React", "Node.js", "TypeScript", "GraphQL", "Docker"], "location": "Mumbai"}
    },
    {
        "text": """
        Python Developer at DataFlow Systems

        DataFlow Systems needs a skilled Python Developer for our data analytics platform.
        Key requirements:
        - 3+ years of Python development experience
        - Expertise in pandas, NumPy, and scikit-learn
        - Experience with SQL databases and ETL processes
        - Knowledge of machine learning algorithms
        - Familiarity with Jupyter notebooks and data visualization

        Location: Pune, India | Salary: ₹14-20 LPA | Type: Full-time
        Benefits: Learning opportunities, flexible hours, health insurance.
        """,
        "metadata": {"source": "job_postings", "company": "DataFlow Systems", "department": "Data Science", "type": "full-time", "skills": ["Python", "pandas", "NumPy", "scikit-learn", "SQL", "ETL", "Machine Learning"], "location": "Pune"}
    },
    {
        "text": """
        React Developer at PixelCraft Studios

        PixelCraft Studios is hiring a React Developer for our creative web development team.
        We require:
        - 2+ years of React.js development experience
        - Proficiency in JavaScript (ES6+), HTML5, and CSS3
        - Experience with Redux or Context API for state management
        - Knowledge of responsive design and cross-browser compatibility
        - Familiarity with version control (Git) and agile methodologies

        Location: Delhi, India | Salary: ₹8-14 LPA | Type: Full-time
        Perks: Creative work environment, flexible hours, team outings.
        """,
        "metadata": {"source": "job_postings", "company": "PixelCraft Studios", "department": "Frontend", "type": "full-time", "skills": ["React.js", "JavaScript", "HTML5", "CSS3", "Redux", "Git"], "location": "Delhi"}
    },
    {
        "text": """
        DevOps Engineer at CloudTech Solutions

        CloudTech Solutions seeks a DevOps Engineer to streamline our deployment processes.
        Requirements:
        - 3+ years of experience in DevOps practices
        - Proficiency in AWS, Docker, and Kubernetes
        - Experience with Jenkins, GitLab CI/CD
        - Knowledge of infrastructure as code (Terraform, CloudFormation)
        - Strong scripting skills in Python or Bash

        Location: Hyderabad, India | Salary: ₹16-24 LPA | Type: Full-time
        Benefits: Competitive salary, health benefits, career growth opportunities.
        """,
        "metadata": {"source": "job_postings", "company": "CloudTech Solutions", "department": "DevOps", "type": "full-time", "skills": ["AWS", "Docker", "Kubernetes", "Jenkins", "GitLab CI/CD", "Terraform", "Python"], "location": "Hyderabad"}
    },
    {
        "text": """
        Mobile App Developer at AppSphere

        AppSphere is looking for a Mobile App Developer to create innovative mobile experiences.
        We need:
        - 2+ years of React Native or Flutter development experience
        - Proficiency in JavaScript/TypeScript for React Native
        - Experience with mobile app deployment to App Store and Play Store
        - Knowledge of state management (Redux, MobX)
        - Familiarity with REST APIs and GraphQL

        Location: Chennai, India | Salary: ₹10-16 LPA | Type: Full-time
        Perks: Innovative projects, flexible work, learning budget.
        """,
        "metadata": {"source": "job_postings", "company": "AppSphere", "department": "Mobile", "type": "full-time", "skills": ["React Native", "Flutter", "JavaScript", "TypeScript", "Redux", "GraphQL"], "location": "Chennai"}
    },
    {
        "text": """
        Data Scientist at Insight Analytics

        Insight Analytics is hiring a Data Scientist to extract insights from complex datasets.
        Requirements:
        - 3+ years of experience in data science and analytics
        - Proficiency in Python, R, and SQL
        - Experience with machine learning frameworks (TensorFlow, PyTorch)
        - Strong statistical analysis and modeling skills
        - Knowledge of data visualization tools (Tableau, Power BI)

        Location: Gurgaon, India | Salary: ₹18-28 LPA | Type: Full-time
        Benefits: Research opportunities, conference attendance, top-tier benefits.
        """,
        "metadata": {"source": "job_postings", "company": "Insight Analytics", "department": "Data Science", "type": "full-time", "skills": ["Python", "R", "SQL", "TensorFlow", "PyTorch", "Tableau", "Power BI"], "location": "Gurgaon"}
    },
    {
        "text": """
        Backend Developer at ServerLogic

        ServerLogic needs a Backend Developer for our scalable web services.
        Key skills required:
        - 3+ years of backend development experience
        - Proficiency in Node.js, Express.js, and MongoDB
        - Experience with RESTful and GraphQL APIs
        - Knowledge of authentication and security best practices
        - Familiarity with Redis and message queues

        Location: Noida, India | Salary: ₹12-18 LPA | Type: Full-time
        Perks: Modern tech stack, flexible working, health insurance.
        """,
        "metadata": {"source": "job_postings", "company": "ServerLogic", "department": "Backend", "type": "full-time", "skills": ["Node.js", "Express.js", "MongoDB", "GraphQL", "Redis"], "location": "Noida"}
    },
    {
        "text": """
        QA Engineer at QualityFirst

        QualityFirst is seeking a QA Engineer to ensure product excellence.
        We require:
        - 2+ years of software testing experience
        - Proficiency in manual and automated testing
        - Experience with Selenium, Cypress, or similar tools
        - Knowledge of testing methodologies (Agile, TDD, BDD)
        - Strong attention to detail and problem-solving skills

        Location: Ahmedabad, India | Salary: ₹6-12 LPA | Type: Full-time
        Benefits: Stable work environment, learning opportunities, work-life balance.
        """,
        "metadata": {"source": "job_postings", "company": "QualityFirst", "department": "QA", "type": "full-time", "skills": ["Selenium", "Cypress", "Manual Testing", "Automated Testing", "Agile"], "location": "Ahmedabad"}
    },
    {
        "text": """
        Frontend Developer at UI Wizards

        UI Wizards is looking for a Frontend Developer to create stunning user interfaces.
        Requirements:
        - 2+ years of frontend development experience
        - Expertise in React.js, Vue.js, or Angular
        - Proficiency in CSS frameworks (Tailwind, Bootstrap)
        - Experience with responsive design and accessibility
        - Knowledge of JavaScript build tools (Webpack, Vite)

        Location: Jaipur, India | Salary: ₹8-14 LPA | Type: Full-time
        Perks: Creative projects, flexible hours, design-focused culture.
        """,
        "metadata": {"source": "job_postings", "company": "UI Wizards", "department": "Frontend", "type": "full-time", "skills": ["React.js", "Vue.js", "Angular", "Tailwind", "Bootstrap", "Webpack"], "location": "Jaipur"}
    },
    {
        "text": """
        Machine Learning Engineer at AI Innovations

        AI Innovations seeks a Machine Learning Engineer for our AI-driven products.
        We need:
        - 3+ years of ML engineering experience
        - Proficiency in Python, TensorFlow, and PyTorch
        - Experience with MLOps and model deployment
        - Knowledge of cloud platforms (AWS, GCP, Azure)
        - Strong understanding of algorithms and data structures

        Location: Bangalore, India | Salary: ₹20-30 LPA | Type: Full-time
        Benefits: Cutting-edge projects, research time, competitive compensation.
        """,
        "metadata": {"source": "job_postings", "company": "AI Innovations", "department": "ML/AI", "type": "full-time", "skills": ["Python", "TensorFlow", "PyTorch", "MLOps", "AWS", "GCP", "Azure"], "location": "Bangalore"}
    },
    {
        "text": """
        Product Manager at TechVision

        TechVision is hiring a Product Manager to drive product strategy and execution.
        Requirements:
        - 3+ years of product management experience
        - Experience in agile development methodologies
        - Strong analytical and problem-solving skills
        - Excellent communication and stakeholder management
        - Technical background or understanding of software development

        Location: Mumbai, India | Salary: ₹18-28 LPA | Type: Full-time
        Perks: Strategic role, growth opportunities, leadership development.
        """,
        "metadata": {"source": "job_postings", "company": "TechVision", "department": "Product", "type": "full-time", "skills": ["Product Management", "Agile", "Analytics", "Stakeholder Management"], "location": "Mumbai"}
    }
]

def main():
    print("Adding sample job postings to ChromaDB...")

    try:
        vector_store = VectorStore()

        texts = [doc["text"].strip() for doc in SAMPLE_DOCUMENTS]
        metadatas = [doc["metadata"] for doc in SAMPLE_DOCUMENTS]

        ids = vector_store.add_job_postings(texts, metadatas)
        print(f"✓ Added {len(ids)} job postings to ChromaDB")

    except Exception as e:
        print(f"✗ Error adding job postings: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()

