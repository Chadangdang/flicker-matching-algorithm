import pandas as pd


class UserFilteringSystem:
    """A system for filtering and matching users based on desired attributes."""
    
    def __init__(self, file_path):
        """Initialize the system by loading user data from CSV or Excel file."""
        if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
            self.df = pd.read_excel(file_path)
        else:
            self.df = pd.read_csv(file_path)
        self.unique_values = {}
        
        # Initialize class variables for each column
        self.unique_role = []
        self.unique_skills = []
        self.unique_commitment = []
        self.unique_scale = []
        self.unique_industry = []
        
        self.display_dataset_info()
    
    def display_dataset_info(self):
        """Display basic information about the loaded dataset."""
        print(self.df.head())
        print(f"\nDataset shape: {self.df.shape}")
        print(f"\nColumns: {self.df.columns.tolist()}")
        self.extract_unique_values()
    
    def extract_unique_values(self):
        """Extract unique values for each column in the dataset."""
        for column in self.df.columns:
            if column.lower() == 'skills':
                # For skills column, split by delimiter and extract individual skills
                all_skills = set()
                for value in self.df[column].dropna():
                    if isinstance(value, str):
                        skills = [skill.strip() for skill in value.split(';')]
                        all_skills.update(skills)
                unique_list = sorted(list(all_skills))
                self.unique_values[column] = unique_list
                self.unique_skills = unique_list
            else:
                # For other columns, get unique values normally
                unique_list = self.df[column].unique().tolist()
                self.unique_values[column] = unique_list
                
                # Store in corresponding class variable
                if column.lower() == 'role':
                    self.unique_role = unique_list
                elif column.lower() == 'commitment':
                    self.unique_commitment = unique_list
                elif column.lower() == 'scale':
                    self.unique_scale = unique_list
                elif column.lower() == 'industry':
                    self.unique_industry = unique_list
        
        print("\n=== Unique Values by Column ===\n")
        for column, values in self.unique_values.items():
            print(f"{column}:")
            print(f"  Count: {len(values)}")
            print(f"  Values: {values}\n")
    
    def filter_by_attributes(self, desired_role=None, desired_skills=None, 
                            desired_commitment_level=None, desired_scale=None, 
                            desired_industry=None):
        INDUSTRY_WEIGHT = 10
        SKILL_WEIGHT = 5
        ROLE_WEIGHT = 3
        SCALE_WEIGHT = 2
        COMMITMENT_WEIGHT = 2
        """
        Filter users by desired attributes. If no exact matches, sort by best fit.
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
                user_skills = set(row['skills'].split(';'))
                matching_skills = sum(1 for skill in desired_skills if skill.lower() in user_skills)
                score += matching_skills * SKILL_WEIGHT
            
            # Check commitment level match
            if desired_commitment_level:
                if abs(row['commitment'] - desired_commitment_level) == 0:
                    score += COMMITMENT_WEIGHT
                else:
                    score += max(0, COMMITMENT_WEIGHT - abs(row['commitment'] - desired_commitment_level))
            
            # Check scale match
            if desired_scale:
                if row['scale'] == desired_scale:
                    score += SCALE_WEIGHT
                else:
                    score += max(0, SCALE_WEIGHT - abs(row['scale'] - desired_scale))
            
            # Check industry match
            if desired_industry and row['industry'].lower() == desired_industry.lower():
                score += INDUSTRY_WEIGHT
            
            match_scores.append(score)
        
        filtered_df['match_score'] = match_scores
        
        # Try exact match first
        exact_match = filtered_df.copy()
        if desired_role:
            exact_match = exact_match[exact_match['role'].str.lower() == desired_role.lower()]
        if desired_skills and len(exact_match) > 0:
            exact_match = exact_match[exact_match['skills'].str.contains('|'.join(desired_skills), case=False, regex=True)]
        if desired_commitment_level and len(exact_match) > 0:
            exact_match = exact_match[exact_match['commitment'] == desired_commitment_level]
        if desired_scale and len(exact_match) > 0:
            exact_match = exact_match[exact_match['scale'] == desired_scale]
        if desired_industry and len(exact_match) > 0:
            exact_match = exact_match[exact_match['industry'].str.lower() == desired_industry.lower()]
        
        # If exact matches found, return them sorted by match score
        if len(exact_match) > 0:
            return exact_match.sort_values('match_score', ascending=False).drop('match_score', axis=1)
        
        # Otherwise, sort by best fit (match score)
        return filtered_df.sort_values('match_score', ascending=False).drop('match_score', axis=1)
    
    def get_user_input(self):
        """Get filtering criteria from user input."""
        print("\n=== User Filtering System ===\n")
        desired_role = input("Enter desired role (or press Enter to skip): ").strip() or None
        desired_industry = input("Enter desired industry (or press Enter to skip): ").strip() or None
        
        desired_skills = []
        print("Enter desired skills (one per line, press Enter twice when done):")
        while True:
            skill = input("  - ").strip()
            if not skill:
                if desired_skills:
                    break
                continue
            desired_skills.append(skill)
        
        try:
            commitment_input = input("Enter desired commitment level 1-5 (or press Enter to skip): ").strip()
            desired_commitment_level = int(commitment_input) if commitment_input else None
        except ValueError:
            desired_commitment_level = None
        
        try:
            scale_input = input("Enter desired scale 1-4 (or press Enter to skip): ").strip()
            desired_scale = int(scale_input) if scale_input else None
        except ValueError:
            desired_scale = None
        
        return {
            'role': desired_role,
            'skills': desired_skills or None,
            'commitment_level': desired_commitment_level,
            'scale': desired_scale,
            'industry': desired_industry
        }
    
    def display_results(self, results):
        """Display the filtered results."""
        print(f"\n=== Results (Total: {len(results)} matches) ===\n")
        print(results.to_string())
    
    def run(self):
        """Run the filtering system with user input."""
        criteria = self.get_user_input()
        results = self.filter_by_attributes(
            desired_role=criteria['role'],
            desired_skills=criteria['skills'],
            desired_commitment_level=criteria['commitment_level'],
            desired_scale=criteria['scale'],
            desired_industry=criteria['industry']
        )
        self.display_results(results)


if __name__ == "__main__":
    system = UserFilteringSystem('flicker_users_mock.csv')
    system.run()
