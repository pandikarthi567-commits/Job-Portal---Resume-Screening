from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import re
import nltk
from nltk.corpus import stopwords

nltk.download("stopwords", quiet=True)

stop_words = set(stopwords.words("english"))


def clean_text(text):
    if not text:
        return ""

    text = text.lower()
    text = re.sub(r"[^a-zA-Z0-9+#.\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    words = text.split()
    words = [w for w in words if w not in stop_words]

    return " ".join(words)


def extract_keywords(text):
    cleaned = clean_text(text)
    words = cleaned.split()

    # Keep meaningful words (length > 2)
    keywords = [w for w in words if len(w) > 2]

    return set(keywords)


def compute_similarity_score(resume_text, job_description):
    cleaned_resume = clean_text(resume_text)
    cleaned_job = clean_text(job_description)

    if not cleaned_resume or not cleaned_job:
        return 0.0

    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    vectors = vectorizer.fit_transform([cleaned_resume, cleaned_job])
    similarity = cosine_similarity(vectors)[0][1]

    return round(similarity * 100, 2)


def analyze_resume_match(resume_text, job_description):
    cleaned_resume = clean_text(resume_text)
    cleaned_job = clean_text(job_description)

    if not cleaned_resume or not cleaned_job:
        return {
            "match_score": 0.0,
            "matched_skills": [],
            "missing_skills": [],
            "similarity_score": 0.0
        }

    # ✅ Dynamic keyword extraction
    resume_keywords = extract_keywords(resume_text)
    job_keywords = extract_keywords(job_description)

    # ✅ Match & missing
    matched = sorted(resume_keywords.intersection(job_keywords))
    missing = sorted(job_keywords.difference(resume_keywords))

    # ✅ Similarity score
    similarity_score = compute_similarity_score(resume_text, job_description)

    # ✅ Skill match percentage
    skill_score = (len(matched) / len(job_keywords)) * 100 if job_keywords else 0

    # ✅ Final score (balanced)
    final_score = (similarity_score * 0.6) + (skill_score * 0.4)

    return {
        "match_score": round(final_score, 2),
        "matched_skills": matched,
        "missing_skills": missing,
        "similarity_score": similarity_score,
        "skill_score": round(skill_score, 2)
    }


def match_resume(resume_text, job_description):
    result = analyze_resume_match(resume_text, job_description)
    return result["match_score"]