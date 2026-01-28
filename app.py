from flask import Flask, render_template, request, redirect, url_for, send_from_directory, jsonify
import os
import pandas as pd

app = Flask(__name__)

# Weight constants from test.py
INDUSTRY_WEIGHT = 10
SKILL_WEIGHT = 5
ROLE_WEIGHT = 3
SCALE_WEIGHT = 2
COMMITMENT_WEIGHT = 2

class UserFilteringSystem:
    """A system for filtering and matching users based on desired attributes."""
    
    def __init__(self, file_path):
        """Initialize the system by loading user data from CSV or Excel file."""
        if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            self.df = pd.read_excel(file_path)
        else:
            self.df = pd.read_csv(file_path)
    
    def filter_by_attributes(self, desired_role=None, desired_skills=None, 
                            desired_commitment_level=None, desired_scale=None, 
                            desired_industry=None):
        """
        Filter users by desired attributes and calculate match scores.
        Returns sorted DataFrame with match_score column.
        """
        filtered_df = self.df.copy()
        match_scores = []
        
        # Apply filters and calculate match scores
        for idx, row in filtered_df.iterrows():
            score = 0
            
            # Check role match
            if desired_role and row['role'].lower() == desired_role.lower():
                score += ROLE_WEIGHT
            
            # Check skills match
            if desired_skills:
                user_skills = [skill.strip().lower() for skill in row['skills'].split(';')]
                for desired_skill in desired_skills:
                    if any(desired_skill.lower() in us for us in user_skills):
                        score += SKILL_WEIGHT
            
            # Check commitment level match
            if desired_commitment_level:
                commit_diff = abs(row['commitment'] - desired_commitment_level)
                if commit_diff == 0:
                    score += COMMITMENT_WEIGHT
                else:
                    score += max(0, COMMITMENT_WEIGHT - commit_diff)
            
            # Check scale match
            if desired_scale:
                scale_diff = abs(row['scale'] - desired_scale)
                if scale_diff == 0:
                    score += SCALE_WEIGHT
                else:
                    score += max(0, SCALE_WEIGHT - scale_diff)
            
            # Check industry match
            if desired_industry and row['industry'].lower() == desired_industry.lower():
                score += INDUSTRY_WEIGHT
            
            match_scores.append(score)
        
        filtered_df['match_score'] = match_scores
        
        # Sort by match score descending
        return filtered_df.sort_values('match_score', ascending=False)

# Initialize the filtering system
csv_path = os.path.join(app.root_path, 'flicker_users_mock', 'flicker_users_mock.csv')
filtering_system = UserFilteringSystem(csv_path)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        role = request.form.get("role")
        skills = request.form.getlist("skills")
        commitment = request.form.get("commitment")
        scale = request.form.get("scale")
        industry = request.form.get("industry")
        
        # Validate that all fields are filled
        if role and skills and commitment and scale and industry:
            # Format skills for URL
            skills_str = "|".join(skills)
            return redirect(url_for('result', 
                                    role=role, 
                                    skills=skills_str,
                                    commitment=commitment,
                                    scale=scale,
                                    industry=industry))
    
    return render_template("index.html")

@app.route("/result")
def result():
    role = request.args.get("role")
    skills_str = request.args.get("skills")
    commitment = request.args.get("commitment")
    scale = request.args.get("scale")
    industry = request.args.get("industry")
    
    # Parse skills
    skills = skills_str.split("|") if skills_str else []
    
    # Run the matching algorithm
    results = filtering_system.filter_by_attributes(
        desired_role=role,
        desired_skills=skills,
        desired_commitment_level=int(commitment) if commitment else None,
        desired_scale=int(scale) if scale else None,
        desired_industry=industry
    )
    
    # Get top 50 matches
    top_50 = results.head(50)
    
    # Convert to list of dictionaries for easy template rendering
    matches = top_50.to_dict('records')
    
    # Get best match
    best_match = matches[0] if matches else None
    
    return render_template("result.html", 
                          role=role,
                          skills=skills,
                          commitment=commitment,
                          scale=scale,
                          industry=industry,
                          best_match=best_match,
                          matches=matches)

# API endpoint for getting matches (optional - if you want to keep JavaScript approach)
@app.route("/api/matches")
def api_matches():
    role = request.args.get("role")
    skills_str = request.args.get("skills")
    commitment = request.args.get("commitment")
    scale = request.args.get("scale")
    industry = request.args.get("industry")
    
    # Parse skills
    skills = skills_str.split("|") if skills_str else []
    
    # Run the matching algorithm
    results = filtering_system.filter_by_attributes(
        desired_role=role,
        desired_skills=skills,
        desired_commitment_level=int(commitment) if commitment else None,
        desired_scale=int(scale) if scale else None,
        desired_industry=industry
    )
    
    # Get top 50 matches
    top_50 = results.head(50)
    
    # Convert to JSON
    return jsonify(top_50.to_dict('records'))

# Serve the CSV file (for client-side operations if needed)
@app.route("/flicker_users_mock/<path:filename>")
def serve_csv(filename):
    """
    Serve CSV files from the flicker_users_mock directory.
    This allows the JavaScript fetch() calls to load the CSV data.
    """
    csv_directory = os.path.join(app.root_path, 'flicker_users_mock')
    return send_from_directory(csv_directory, filename)

if __name__ == "__main__":
    app.run(debug=True)