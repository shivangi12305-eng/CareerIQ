import pandas as pd
import random

roles = [
    "Data Analyst", "Business Analyst", "Software Engineer", "Frontend Developer",
    "Backend Developer", "Full Stack Developer", "Data Scientist", "ML Engineer",
    "Python Developer", "Java Developer", "QA Engineer", "Cloud Engineer",
    "DevOps Engineer", "Product Analyst", "BI Developer"
]

companies = [
    "TCS", "Infosys", "Wipro", "Accenture", "Deloitte", "Capgemini",
    "Cognizant", "HCLTech", "Tech Mahindra", "IBM", "Oracle", "Amazon",
    "Microsoft", "Google", "Flipkart", "Paytm", "PhonePe", "Zoho"
]

locations = [
    "Bangalore", "Hyderabad", "Pune", "Delhi", "Noida",
    "Gurugram", "Mumbai", "Chennai", "Kolkata", "Remote"
]

skills_map = {
    "Data Analyst": "Python SQL Excel PowerBI Tableau",
    "Business Analyst": "Excel SQL PowerBI Communication",
    "Software Engineer": "Java DSA MySQL OOP",
    "Frontend Developer": "HTML CSS JavaScript React",
    "Backend Developer": "NodeJS Express MongoDB SQL",
    "Full Stack Developer": "React NodeJS MongoDB JavaScript",
    "Data Scientist": "Python MachineLearning Pandas NumPy Statistics",
    "ML Engineer": "Python MachineLearning TensorFlow Pandas",
    "Python Developer": "Python Django Flask SQL",
    "Java Developer": "Java SpringBoot MySQL DSA",
    "QA Engineer": "Testing Selenium Java SQL",
    "Cloud Engineer": "AWS Azure Linux Docker",
    "DevOps Engineer": "Docker Kubernetes Jenkins AWS",
    "Product Analyst": "SQL Excel Analytics PowerBI",
    "BI Developer": "PowerBI Tableau SQL Excel"
}

salaries = [
    "3-5 LPA", "4-6 LPA", "5-8 LPA", "6-10 LPA",
    "8-12 LPA", "12-18 LPA", "15000/month", "25000/month"
]

employment_types = ["Full-time", "Internship", "Remote", "Hybrid"]

experience = ["0-1 years", "1-2 years", "2-3 years", "3+ years"]

posted_dates = ["Today", "1 day ago", "2 days ago", "3 days ago", "1 week ago", "2 weeks ago"]

sources = ["LinkedIn", "Naukri", "Indeed", "Wellfound", "Company Careers"]

apply_links = {
    "LinkedIn": "https://www.linkedin.com/jobs/",
    "Naukri": "https://www.naukri.com/",
    "Indeed": "https://in.indeed.com/",
    "Wellfound": "https://wellfound.com/jobs",
    "Company Careers": "https://www.google.com/search?q=company+careers"
}

jobs = []

for i in range(250):
    role = random.choice(roles)
    company = random.choice(companies)
    location = random.choice(locations)
    source = random.choice(sources)

    jobs.append({
        "job_title": role,
        "company": company,
        "location": location,
        "salary": random.choice(salaries),
        "employment_type": random.choice(employment_types),
        "experience": random.choice(experience),
        "posted_date": random.choice(posted_dates),
        "skills": skills_map[role],
        "description": f"{company} is hiring for {role}. The candidate should have knowledge of {skills_map[role]} and be able to work on real-world projects.",
        "source": source,
        "apply_link": apply_links[source]
    })

df = pd.DataFrame(jobs)

df.to_csv("jobs.csv", index=False)

print("jobs.csv created successfully with 250 jobs.")