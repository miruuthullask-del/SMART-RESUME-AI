import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import re
import json
from datetime import datetime
from collections import Counter
import os

class SimpleResumeAnalyzer:
    def __init__(self):
        self.setup_keyword_libraries()
        
    def setup_keyword_libraries(self):
        """Initialize keyword libraries"""
        self.action_verbs = [
            'managed', 'led', 'directed', 'supervised', 'oversaw', 'coordinated',
            'achieved', 'accomplished', 'exceeded', 'attained', 'delivered',
            'created', 'developed', 'designed', 'built', 'established',
            'improved', 'enhanced', 'optimized', 'streamlined', 'increased',
            'analyzed', 'evaluated', 'assessed', 'researched', 'investigated'
        ]
        
        self.soft_skills = [
            'leadership', 'teamwork', 'communication', 'problem solving',
            'critical thinking', 'adaptability', 'creativity', 'time management',
            'collaboration', 'analytical', 'strategic', 'innovative'
        ]
        
        self.technical_skills = [
            'python', 'java', 'javascript', 'sql', 'html', 'css', 'react',
            'machine learning', 'data analysis', 'aws', 'azure', 'docker',
            'git', 'agile', 'scrum', 'project management'
        ]

    def analyze_grammar(self, text):
        """Simple grammar analysis"""
        # Common grammar patterns to check
        issues = []
        
        # Check for passive voice
        passive_matches = re.findall(r'\b(am|is|are|was|were|be|being|been)\s+\w+ed\b', text.lower())
        if passive_matches:
            issues.append(f"Found {len(passive_matches)} instances of passive voice")
            
        # Check for long sentences (more than 25 words)
        sentences = re.split(r'[.!?]+', text)
        long_sentences = [s for s in sentences if len(s.split()) > 25]
        if long_sentences:
            issues.append(f"Found {len(long_sentences)} very long sentences")
            
        # Check for spelling of common words (simplified)
        common_misspellings = {
            'responsibility': 'responsibility',
            'experience': 'experience', 
            'achievement': 'achievement',
            'professional': 'professional',
            'communication': 'communication'
        }
        
        for correct, wrong in common_misspellings.items():
            if wrong in text.lower():
                issues.append(f"Possible misspelling: '{wrong}' should be '{correct}'")
                
        return {
            'issues': issues,
            'issue_count': len(issues),
            'passive_voice_count': len(passive_matches)
        }

    def analyze_keywords(self, text, job_description=None):
        """Analyze keyword usage"""
        text_lower = text.lower()
        
        # Find keywords in text
        found_action_verbs = [verb for verb in self.action_verbs if verb in text_lower]
        found_soft_skills = [skill for skill in self.soft_skills if skill in text_lower]
        found_technical_skills = [skill for skill in self.technical_skills if skill in text_lower]
        
        # Calculate scores
        action_verb_score = (len(found_action_verbs) / len(self.action_verbs)) * 100
        soft_skills_score = (len(found_soft_skills) / len(self.soft_skills)) * 100
        technical_skills_score = (len(found_technical_skills) / len(self.technical_skills)) * 100
        
        # Job description matching (simplified)
        jd_similarity = 0
        missing_keywords = []
        if job_description:
            jd_lower = job_description.lower()
            jd_words = set(re.findall(r'\b[a-z]{4,}\b', jd_lower))
            resume_words = set(re.findall(r'\b[a-z]{4,}\b', text_lower))
            common_words = jd_words.intersection(resume_words)
            jd_similarity = (len(common_words) / len(jd_words)) * 100 if jd_words else 0
            missing_keywords = list(jd_words - resume_words)[:10]
        
        return {
            'found_keywords': {
                'action_verbs': found_action_verbs,
                'soft_skills': found_soft_skills,
                'technical_skills': found_technical_skills
            },
            'scores': {
                'action_verbs': action_verb_score,
                'soft_skills': soft_skills_score,
                'technical_skills': technical_skills_score,
                'jd_similarity': jd_similarity
            },
            'missing_keywords': missing_keywords
        }

    def analyze_structure(self, text):
        """Analyze resume structure"""
        text_lower = text.lower()
        
        sections = {
            'contact': bool(re.search(r'(contact|phone|email|address|linkedin)', text_lower)),
            'summary': bool(re.search(r'(summary|objective|profile|about)', text_lower)),
            'experience': bool(re.search(r'(experience|work history|employment)', text_lower)),
            'education': bool(re.search(r'(education|academic|degree|qualifications)', text_lower)),
            'skills': bool(re.search(r'(skills|technical skills|competencies)', text_lower))
        }
        
        # Count achievements and metrics
        achievements = len(re.findall(r'\d+%|\$\d+|\d+\s*(?:years?|months?)', text))
        bullet_points = len(re.findall(r'•|\*|\-|\d+\.', text))
        
        structure_score = (sum(sections.values()) / len(sections)) * 100
        
        return {
            'sections': sections,
            'achievements': achievements,
            'bullet_points': bullet_points,
            'score': structure_score
        }

    def analyze_impact(self, text):
        """Analyze impact and achievements"""
        sentences = re.split(r'[.!?]+', text)
        achievement_words = ['increased', 'decreased', 'improved', 'reduced', 'saved', 
                           'achieved', 'accomplished', 'exceeded', 'led to', 'resulted in']
        
        achievement_sentences = []
        for sentence in sentences:
            if any(word in sentence.lower() for word in achievement_words):
                achievement_sentences.append(sentence.strip())
        
        achievement_ratio = (len(achievement_sentences) / len(sentences)) * 100 if sentences else 0
        
        return {
            'achievement_sentences': achievement_sentences,
            'achievement_ratio': achievement_ratio,
            'impact_score': min(100, achievement_ratio * 2)
        }

    def generate_recommendations(self, analysis):
        """Generate improvement recommendations"""
        recommendations = []
        
        # Grammar recommendations
        if analysis['grammar']['issue_count'] > 0:
            recommendations.append({
                'priority': 'medium',
                'category': 'Writing',
                'title': 'Improve Writing Quality',
                'description': f"Found {analysis['grammar']['issue_count']} writing issues that need attention.",
                'actions': [
                    "Review for passive voice and rewrite actively",
                    "Break long sentences into shorter ones",
                    "Proofread for spelling and grammar"
                ]
            })
        
        # Keyword recommendations
        keywords = analysis['keywords']
        if keywords['scores']['action_verbs'] < 50:
            recommendations.append({
                'priority': 'high',
                'category': 'Keywords',
                'title': 'Add More Action Verbs',
                'description': "Use more powerful action verbs to demonstrate impact.",
                'actions': [
                    "Start bullet points with action verbs",
                    "Use varied verbs from different categories",
                    "Show what you accomplished, not just what you did"
                ]
            })
        
        if analysis.get('job_description') and keywords['scores']['jd_similarity'] < 50:
            recommendations.append({
                'priority': 'high',
                'category': 'Targeting',
                'title': 'Better Match Job Requirements',
                'description': "Low alignment with job description keywords.",
                'actions': [
                    "Add missing keywords from job description",
                    "Highlight relevant skills and experience",
                    "Mirror the language used in the job posting"
                ]
            })
        
        # Structure recommendations
        structure = analysis['structure']
        missing_sections = [section for section, present in structure['sections'].items() if not present]
        if missing_sections:
            recommendations.append({
                'priority': 'medium',
                'category': 'Structure',
                'title': 'Add Missing Sections',
                'description': f"Consider adding: {', '.join(missing_sections)} sections.",
                'actions': [f"Add a clear {section} section" for section in missing_sections]
            })
        
        if structure['achievements'] < 3:
            recommendations.append({
                'priority': 'high',
                'category': 'Impact',
                'title': 'Quantify Your Achievements',
                'description': "Add numbers and metrics to demonstrate impact.",
                'actions': [
                    "Include percentages (increased sales by 25%)",
                    "Add dollar amounts (saved $50K annually)",
                    "Specify timeframes (reduced processing time by 30%)"
                ]
            })
        
        return recommendations

    def calculate_overall_score(self, analysis):
        """Calculate overall resume score"""
        weights = {
            'grammar': 0.20,
            'keywords': 0.35,
            'structure': 0.25,
            'impact': 0.20
        }
        
        scores = {
            'grammar': max(0, 100 - (analysis['grammar']['issue_count'] * 10)),
            'keywords': analysis['keywords']['scores']['jd_similarity'] if analysis.get('job_description') else 70,
            'structure': analysis['structure']['score'],
            'impact': analysis['impact']['impact_score']
        }
        
        overall = sum(scores[cat] * weight for cat, weight in weights.items())
        
        return {
            'overall': overall,
            'category_scores': scores,
            'grade': self._get_grade(overall)
        }
    
    def _get_grade(self, score):
        """Convert score to letter grade"""
        if score >= 90: return "A+"
        elif score >= 80: return "A"
        elif score >= 70: return "B"
        elif score >= 60: return "C"
        else: return "Needs Work"

    def analyze_resume(self, resume_text, job_description=None):
        """Complete resume analysis"""
        analysis = {
            'grammar': self.analyze_grammar(resume_text),
            'keywords': self.analyze_keywords(resume_text, job_description),
            'structure': self.analyze_structure(resume_text),
            'impact': self.analyze_impact(resume_text),
            'job_description': job_description is not None
        }
        
        analysis['recommendations'] = self.generate_recommendations(analysis)
        analysis['scoring'] = self.calculate_overall_score(analysis)
        
        return analysis

class ResumeAnalyzerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SmartResume AI - Simple Edition")
        self.root.geometry("1000x700")
        
        self.analyzer = SimpleResumeAnalyzer()
        self.current_analysis = None
        
        self.create_widgets()
        
    def create_widgets(self):
        """Create the main application widgets"""
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(header_frame, text="📄 SmartResume AI", 
                 font=('Arial', 20, 'bold')).pack()
        ttk.Label(header_frame, text="Simple Resume Analysis Tool", 
                 font=('Arial', 12)).pack()
        
        # Upload section
        upload_frame = ttk.LabelFrame(main_frame, text="1. Upload Resume", padding=10)
        upload_frame.pack(fill=tk.X, pady=10)
        
        # File selection
        file_frame = ttk.Frame(upload_frame)
        file_frame.pack(fill=tk.X, pady=5)
        
        ttk.Label(file_frame, text="Resume File:").pack(side=tk.LEFT)
        
        self.file_path = tk.StringVar(value="No file selected")
        file_entry = ttk.Entry(file_frame, textvariable=self.file_path, width=50, state='readonly')
        file_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(file_frame, text="Browse...", command=self.browse_file).pack(side=tk.LEFT)
        
        # Manual text input
        text_frame = ttk.LabelFrame(upload_frame, text="Or Paste Resume Text", padding=5)
        text_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.resume_text = scrolledtext.ScrolledText(text_frame, height=8, font=('Arial', 10))
        self.resume_text.pack(fill=tk.BOTH, expand=True)
        
        # Job description
        jd_frame = ttk.LabelFrame(main_frame, text="2. Job Description (Optional)", padding=10)
        jd_frame.pack(fill=tk.X, pady=10)
        
        self.jd_text = scrolledtext.ScrolledText(jd_frame, height=6, font=('Arial', 10))
        self.jd_text.pack(fill=tk.BOTH, expand=True)
        
        # Analyze button
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.analyze_btn = ttk.Button(button_frame, text="🚀 Analyze Resume", 
                                     command=self.analyze_resume)
        self.analyze_btn.pack(pady=5)
        
        # Results notebook
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Results tabs
        self.setup_results_tab()
        self.setup_recommendations_tab()
        
    def setup_results_tab(self):
        """Setup results display tab"""
        results_frame = ttk.Frame(self.notebook)
        self.notebook.add(results_frame, text="📊 Results")
        
        # Score display
        score_frame = ttk.LabelFrame(results_frame, text="Overall Score", padding=10)
        score_frame.pack(fill=tk.X, pady=5)
        
        self.score_label = ttk.Label(score_frame, text="No analysis yet", font=('Arial', 16, 'bold'))
        self.score_label.pack()
        
        self.grade_label = ttk.Label(score_frame, text="", font=('Arial', 12))
        self.grade_label.pack()
        
        # Detailed results
        details_frame = ttk.LabelFrame(results_frame, text="Detailed Analysis", padding=10)
        details_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.results_text = scrolledtext.ScrolledText(details_frame, font=('Arial', 10))
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
    def setup_recommendations_tab(self):
        """Setup recommendations tab"""
        rec_frame = ttk.Frame(self.notebook)
        self.notebook.add(rec_frame, text="💡 Recommendations")
        
        self.rec_text = scrolledtext.ScrolledText(rec_frame, font=('Arial', 10))
        self.rec_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
    def browse_file(self):
        """Handle file browsing"""
        file_types = [
            ("Text files", "*.txt"),
            ("All files", "*.*")
        ]
        
        filename = filedialog.askopenfilename(
            title="Select Resume File",
            filetypes=file_types
        )
        
        if filename:
            self.file_path.set(filename)
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    content = f.read()
                    self.resume_text.delete('1.0', tk.END)
                    self.resume_text.insert('1.0', content)
            except Exception as e:
                messagebox.showerror("Error", f"Could not read file: {str(e)}")
                
    def analyze_resume(self):
        """Perform resume analysis"""
        resume_text = self.resume_text.get('1.0', tk.END).strip()
        jd_text = self.jd_text.get('1.0', tk.END).strip()
        
        if not resume_text:
            messagebox.showwarning("Warning", "Please enter or upload your resume text first!")
            return
            
        try:
            # Disable button during analysis
            self.analyze_btn.config(state=tk.DISABLED, text="Analyzing...")
            
            # Perform analysis
            analysis = self.analyzer.analyze_resume(resume_text, jd_text if jd_text else None)
            self.current_analysis = analysis
            
            # Display results
            self.display_results(analysis)
            
        except Exception as e:
            messagebox.showerror("Analysis Error", f"Error during analysis: {str(e)}")
        finally:
            self.analyze_btn.config(state=tk.NORMAL, text="🚀 Analyze Resume")
            
    def display_results(self, analysis):
        """Display analysis results"""
        # Update score
        scoring = analysis['scoring']
        self.score_label.config(text=f"Overall Score: {scoring['overall']:.1f}/100")
        self.grade_label.config(text=f"Grade: {scoring['grade']}")
        
        # Update detailed results
        results_text = self.format_detailed_results(analysis)
        self.results_text.delete('1.0', tk.END)
        self.results_text.insert('1.0', results_text)
        
        # Update recommendations
        rec_text = self.format_recommendations(analysis['recommendations'])
        self.rec_text.delete('1.0', tk.END)
        self.rec_text.insert('1.0', rec_text)
        
        # Switch to results tab
        self.notebook.select(0)
        
    def format_detailed_results(self, analysis):
        """Format detailed analysis results"""
        text = "DETAILED ANALYSIS RESULTS\n"
        text += "=" * 50 + "\n\n"
        
        # Grammar results
        grammar = analysis['grammar']
        text += "📝 GRAMMAR & WRITING:\n"
        text += f"• Issues found: {grammar['issue_count']}\n"
        if grammar['issues']:
            for issue in grammar['issues'][:3]:  # Show first 3 issues
                text += f"  - {issue}\n"
        text += f"• Passive voice instances: {grammar['passive_voice_count']}\n\n"
        
        # Keyword results
        keywords = analysis['keywords']
        text += "🔑 KEYWORD ANALYSIS:\n"
        text += f"• Action verbs: {len(keywords['found_keywords']['action_verbs'])} found ({keywords['scores']['action_verbs']:.1f}% coverage)\n"
        text += f"• Soft skills: {len(keywords['found_keywords']['soft_skills'])} found ({keywords['scores']['soft_skills']:.1f}% coverage)\n"
        text += f"• Technical skills: {len(keywords['found_keywords']['technical_skills'])} found ({keywords['scores']['technical_skills']:.1f}% coverage)\n"
        
        if analysis['job_description']:
            text += f"• Job description match: {keywords['scores']['jd_similarity']:.1f}%\n"
            if keywords['missing_keywords']:
                text += f"• Missing important keywords: {', '.join(keywords['missing_keywords'][:5])}\n"
        text += "\n"
        
        # Structure results
        structure = analysis['structure']
        text += "🏗️ STRUCTURE ANALYSIS:\n"
        text += f"• Structure score: {structure['score']:.1f}%\n"
        text += f"• Quantifiable achievements: {structure['achievements']}\n"
        text += f"• Bullet points: {structure['bullet_points']}\n"
        text += "• Sections found:\n"
        for section, found in structure['sections'].items():
            status = "✓" if found else "✗"
            text += f"  {status} {section.title()}\n"
        text += "\n"
        
        # Impact results
        impact = analysis['impact']
        text += "🎯 IMPACT ANALYSIS:\n"
        text += f"• Achievement-oriented sentences: {len(impact['achievement_sentences'])}\n"
        text += f"• Achievement ratio: {impact['achievement_ratio']:.1f}%\n"
        text += f"• Impact score: {impact['impact_score']:.1f}/100\n"
        
        return text
        
    def format_recommendations(self, recommendations):
        """Format recommendations"""
        if not recommendations:
            return "No specific recommendations at this time. Your resume looks good!"
            
        text = "IMPROVEMENT RECOMMENDATIONS\n"
        text += "=" * 50 + "\n\n"
        
        # Group by priority
        high_priority = [r for r in recommendations if r['priority'] == 'high']
        medium_priority = [r for r in recommendations if r['priority'] == 'medium']
        
        if high_priority:
            text += "🔴 HIGH PRIORITY - Fix These First:\n\n"
            for rec in high_priority:
                text += f"• {rec['title']}\n"
                text += f"  Why: {rec['description']}\n"
                text += f"  How to fix:\n"
                for action in rec['actions']:
                    text += f"    - {action}\n"
                text += "\n"
                
        if medium_priority:
            text += "🟡 MEDIUM PRIORITY - Good Improvements:\n\n"
            for rec in medium_priority:
                text += f"• {rec['title']}\n"
                text += f"  Why: {rec['description']}\n"
                text += f"  How to fix:\n"
                for action in rec['actions'][:2]:  # Show first 2 actions
                    text += f"    - {action}\n"
                text += "\n"
                
        return text

def main():
    root = tk.Tk()
    app = ResumeAnalyzerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()